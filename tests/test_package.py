"""Holds the package to Agent Plugins 1.0.0 and to its own security model.

The checks use only the standard library, so running them pulls in no
third-party code. They are stricter than the specification on purpose: the
package promises to carry no credential and nothing that runs on the member's
machine, and each promise is a test here.
"""

import json
import re
import stat
import struct
import unicodedata
import unittest
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"

# 1.0.0 is the version every client we install on accepts. A client rejects a
# manifest whose version it does not know, and Codex 0.179 does not know 1.1.0.
MANIFEST_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
MCP_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json"

# plugin.json fields the specification permits (section 5).
MANIFEST_FIELDS = {
    "$schema",
    "name",
    "version",
    "description",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
    "extensions",
}
# What Claude Code's own manifest adds: where the server file is, and the
# presentation and policy fields that 1.0.0 has no place for.
# The one credential the package asks for, and only in Claude Code: the
# member's Autoke API key, kept by the client and sent as the bearer token.
CLAUDE_KEY_OPTION = "api_key"
CLAUDE_FIELDS = {
    "mcpServers": {
        "autoke": {
            "type": "http",
            "url": "https://mcp.autoke.ai/mcp",
            "headers": {"Authorization": "Bearer ${user_config." + CLAUDE_KEY_OPTION + "}"},
        }
    },
    "displayName": "Autoke",
    "privacyPolicyUrl": "https://autoke.ai/en/privacy-policy",
    "termsOfServiceUrl": "https://autoke.ai/en/terms-of-service",
}
MANIFEST_STRING_FIELDS = MANIFEST_FIELDS - {"author", "keywords", "extensions"}
MANIFEST_URL_FIELDS = ("homepage", "repository")

# Everything the repository may hold at its top level. A new entry is a
# decision, so it is added here in the same change that adds it.
TOP_LEVEL = {
    ".agents",
    ".claude-plugin",
    ".github",
    ".gitignore",
    "LICENSE",
    "README.md",
    "SECURITY.md",
    "assets",
    "mcp.json",
    "plugin.json",
    "skills",
    "tests",
}
IGNORED_NAMES = {".git", ".DS_Store", "__pycache__"}

# The one tool server the package may declare.
MCP_HOSTS = {"mcp.autoke.ai"}
# Tools that server offers. generate_image is left out of some deployments.
SERVER_TOOLS = {
    "generate_post",
    "generate_bio",
    "generate_image",
    "post_now",
    "schedule_post",
    "cancel_scheduled_post",
    "get_account",
    "list_scheduled_posts",
    "create_checkout_link",
    "create_upload_link",
}
TOOL_REFERENCES = "ai.autoke.tool-references"

# Unicode categories that do not show on screen.
HIDDEN_CATEGORIES = {"Cf", "Co", "Cn", "Mn", "Me"}

# The commands a skill may ask an agent to run: send one file to an upload
# address, and prepare a copy of a photo the way the Autoke app does (an
# upright working copy, its size, and the JPEG). None reads or sends a key.
SKILL_COMMANDS = (
    r'curl -sS -T \S+ -H "Content-Type: [a-z]+/[a-z0-9.+-]+" "https://autoke\.ai/api/v3/upload/[A-Z_]+"',
    r"sips -s format bmp \S+ --out \S+",
    r"sips -g pixelWidth -g pixelHeight(?: -g format)? \S+",
    # The option order is part of the rule: with the format after the padding,
    # sips writes a PNG under the .jpg name.
    r"sips -s format jpeg -s formatOptions (?:85|75|65|55|45) -z \d+ \d+(?: -p \d+ \d+ --padColor 000000)? \S+ --out \S+",
)

# The only command a workflow may run.
CHECK_COMMAND = "python3 -I -B -m unittest discover -s tests -v"

# Hosts a link in the package may point at.
LINK_HOSTS = {
    "autoke.ai",
    "docs.autoke.ai",
    "mcp.autoke.ai",
    "pf.kakao.com",
    "github.com",
    "agent-plugins.org",
}
# Hosts that serve other people's pages too: only these paths are ours.
LINK_PATHS = {
    "github.com": ("/yeomyeonggeori/",),
    "pf.kakao.com": ("/_cWaJn",),
}
MAIL_ADDRESSES = {"manager@dawn.kim"}

# `allowed-tools` is left out on purpose: a skill must not pre-approve a tool,
# so that the client still asks before `post_now` or `schedule_post`.
SKILL_FIELDS = {"name", "description", "license", "compatibility", "metadata"}
SKILL_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")

SECRET_PATTERNS = {
    "Autoke API key": re.compile(r"ak_live_[A-Za-z0-9_-]{6,}"),
    "JSON Web Token": re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "bearer token": re.compile(r"(?i)bearer\s+[A-Za-z0-9._~+/-]{20,}"),
    "Stripe key": re.compile(r"[sr]k_(?:live|test)_[A-Za-z0-9]{10,}"),
    "GitHub token": re.compile(r"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,})"),
    "Slack token": re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    "AWS access key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "Stripe webhook secret": re.compile(r"whsec_[A-Za-z0-9]{10,}"),
    "secret key": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    "Google API key": re.compile(r"AIza[0-9A-Za-z_-]{30,}"),
}

MARKDOWN_LINK = re.compile(r"\]\(([^)\s]+)\)")
BARE_URL = re.compile(r"(?i)\b[a-z][a-z0-9+.-]*://[^\s)>\]\"'`]+")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def package_files():
    found = []
    pending = [ROOT]
    while pending:
        for entry in sorted(pending.pop().iterdir()):
            if entry.name in IGNORED_NAMES or entry.suffix in {".pyc", ".pyo"}:
                continue
            if entry.is_dir() and not entry.is_symlink():
                pending.append(entry)
            else:
                found.append(entry)
    return sorted(found)


def text_files():
    return [path for path in package_files() if path.suffix != ".png"]


def skill_directories():
    return sorted(entry for entry in SKILLS.iterdir() if entry.is_dir())


def read_skill(directory):
    """Returns the frontmatter and body of a SKILL.md.

    Frontmatter is kept to plain `key: value` lines and one `metadata` map of
    quoted strings, so it reads the same in every YAML parser a client uses.
    """
    text = (directory / "SKILL.md").read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError(f"{directory.name}: SKILL.md does not start with frontmatter")
    head, separator, body = text[4:].partition("\n---\n")
    if not separator:
        raise ValueError(f"{directory.name}: frontmatter is not closed")
    fields = {}
    metadata = None
    for line in head.split("\n"):
        nested = re.fullmatch(r'  ([A-Za-z0-9.-]+): "([^"\\]*)"', line)
        plain = re.fullmatch(r"([a-z-]+):(?: (.+))?", line)
        if nested and metadata is not None:
            metadata[nested.group(1)] = nested.group(2)
        elif plain and plain.group(1) == "metadata" and plain.group(2) is None:
            metadata = fields["metadata"] = {}
        elif plain and plain.group(2) is not None:
            metadata = None
            key, value = plain.groups()
            if key in fields:
                raise ValueError(f"{directory.name}: {key} is given twice")
            if ": " in value or " #" in value or value[0] in "\"'[{>|*&!%@`":
                raise ValueError(f"{directory.name}: {key} would not read as a plain YAML string")
            fields[key] = value
        else:
            raise ValueError(f"{directory.name}: unsupported frontmatter line {line!r}")
    return fields, body


def links_in(path):
    text = path.read_text(encoding="utf-8")
    targets = set(MARKDOWN_LINK.findall(text)) if path.suffix == ".md" else set()
    return targets | {url.rstrip(".,;:") for url in BARE_URL.findall(text)}


class ManifestTest(unittest.TestCase):
    def setUp(self):
        self.manifest = load(ROOT / "plugin.json")

    def test_it_targets_the_current_schema(self):
        self.assertEqual(self.manifest["$schema"], MANIFEST_SCHEMA)

    def test_it_has_only_fields_the_specification_permits(self):
        self.assertEqual(set(self.manifest) - MANIFEST_FIELDS, set())

    def test_the_name_is_portable(self):
        name = self.manifest["name"]
        self.assertRegex(name, r"\A[a-z0-9](?:[a-z0-9.-]{0,62}[a-z0-9])?\Z")
        self.assertNotIn("--", name)
        self.assertNotIn("..", name)

    def test_every_field_has_its_type(self):
        for field in MANIFEST_STRING_FIELDS & set(self.manifest):
            self.assertIsInstance(self.manifest[field], str, field)
        author = self.manifest["author"]
        self.assertEqual(set(author) - {"name", "email", "url"}, set())
        for value in author.values():
            self.assertIsInstance(value, str)
        for keyword in self.manifest["keywords"]:
            self.assertIsInstance(keyword, str)

    def test_the_version_is_semantic(self):
        self.assertRegex(self.manifest["version"], r"\A\d+\.\d+\.\d+\Z")

    def test_its_addresses_are_https_on_known_hosts(self):
        for field in MANIFEST_URL_FIELDS:
            address = urlsplit(self.manifest[field])
            self.assertEqual(address.scheme, "https", field)
            self.assertIn(address.hostname, LINK_HOSTS, field)


class ToolServerTest(unittest.TestCase):
    def setUp(self):
        self.configuration = load(ROOT / "mcp.json")

    def test_it_targets_the_current_schema_and_nothing_else(self):
        self.assertEqual(set(self.configuration), {"$schema", "mcpServers"})
        self.assertEqual(self.configuration["$schema"], MCP_SCHEMA)

    def test_every_server_is_remote_and_carries_no_headers(self):
        # A stdio server would run a program on the member's machine, and a
        # header is the only place a remote entry could hold a credential.
        for name, server in self.configuration["mcpServers"].items():
            self.assertEqual(set(server), {"type", "url"}, name)
            self.assertEqual(server["type"], "streamable-http", name)

    def test_every_server_is_an_https_address_of_the_service(self):
        for name, server in self.configuration["mcpServers"].items():
            address = urlsplit(server["url"])
            self.assertEqual(address.scheme, "https", name)
            self.assertIn(address.hostname, MCP_HOSTS, name)
            self.assertIsNone(address.port, name)
            self.assertIsNone(address.username, name)
            self.assertIsNone(address.password, name)
            self.assertEqual((address.query, address.fragment), ("", ""), name)

    def test_the_server_is_declared_once(self):
        self.assertEqual(list(self.configuration["mcpServers"]), ["autoke"])
        self.assertFalse((ROOT / ".mcp.json").exists())


class NothingRunsTest(unittest.TestCase):
    def test_no_sync_client_left_a_duplicate(self):
        # The working folder sits in a synced drive, which leaves copies such
        # as "README 2.md". They would be published with everything else.
        copies = [str(path.relative_to(ROOT)) for path in ROOT.rglob("*") if re.search(r" \d+(?:\.[^./]+)*$", path.name) and ".git" not in path.parts]
        self.assertEqual(copies, [])

    def test_the_top_level_holds_only_what_is_listed(self):
        present = {entry.name for entry in ROOT.iterdir()} - IGNORED_NAMES
        self.assertEqual(present - TOP_LEVEL, set())

    def test_there_are_no_hooks(self):
        self.assertEqual([path for path in package_files() if path.name == "hooks.json"], [])

    def test_no_file_is_executable_or_a_link(self):
        for path in package_files():
            self.assertFalse(path.is_symlink(), path)
            self.assertFalse(path.stat().st_mode & (stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH), path)

    def test_the_plugin_ships_only_documents_and_its_icon(self):
        # What a client loads is plugin.json, mcp.json, skills/ and assets/.
        shipped = [
            path
            for path in package_files()
            if path.relative_to(ROOT).parts[0] in {"skills", "assets", ".claude-plugin", ".agents"}
        ]
        for path in shipped:
            self.assertIn(path.suffix, {".md", ".json", ".png"}, path)

    def test_code_lives_only_in_the_checks(self):
        for path in package_files():
            parts = path.relative_to(ROOT).parts
            if path.suffix == ".py":
                self.assertEqual(parts[0], "tests", path)
            if path.suffix in {".yml", ".yaml"}:
                self.assertEqual(parts[0], ".github", path)
            self.assertNotIn(path.suffix, {".sh", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl", ".exe", ".bat", ".ps1"}, path)


class SecretTest(unittest.TestCase):
    def test_no_file_holds_a_credential(self):
        for path in text_files():
            text = path.read_text(encoding="utf-8")
            for kind, pattern in SECRET_PATTERNS.items():
                self.assertIsNone(pattern.search(text), f"{kind} in {path.relative_to(ROOT)}")

    def test_the_claude_manifest_asks_only_for_the_api_key_and_marks_it_sensitive(self):
        options = load(ROOT / ".claude-plugin" / "plugin.json")["userConfig"]
        self.assertEqual(set(options), {CLAUDE_KEY_OPTION})
        option = options[CLAUDE_KEY_OPTION]
        self.assertIs(option["sensitive"], True)
        self.assertIs(option["required"], True)
        self.assertEqual(option["type"], "string")
        self.assertNotIn("default", option)

    def test_the_portable_server_file_carries_no_header(self):
        for server in load(ROOT / "mcp.json")["mcpServers"].values():
            self.assertEqual(set(server), {"type", "url"})


class ClientCatalogTest(unittest.TestCase):
    def setUp(self):
        self.manifest = load(ROOT / "plugin.json")
        self.claude_manifest = load(ROOT / ".claude-plugin" / "plugin.json")

    def test_the_claude_manifest_copies_every_portable_field(self):
        portable = {key: value for key, value in self.manifest.items() if key != "$schema"}
        copied = {key: value for key, value in self.claude_manifest.items() if key not in CLAUDE_FIELDS and key != "userConfig"}
        self.assertEqual(copied, portable)

    def test_the_claude_manifest_adds_only_the_server_with_the_key_header_and_its_listing_fields(self):
        added = {key: value for key, value in self.claude_manifest.items() if key in CLAUDE_FIELDS}
        self.assertEqual(added, CLAUDE_FIELDS)
        # The server Claude Code connects to is the one the portable file declares.
        portable_servers = load(ROOT / "mcp.json")["mcpServers"]
        self.assertEqual(set(added["mcpServers"]), set(portable_servers))
        for name, server in added["mcpServers"].items():
            self.assertEqual(server["url"], portable_servers[name]["url"])

    def test_the_claude_catalog_lists_only_this_plugin(self):
        catalog = load(ROOT / ".claude-plugin" / "marketplace.json")
        self.assertEqual(catalog["plugins"], [{"name": self.manifest["name"], "source": "./"}])

    def test_the_codex_catalog_lists_only_this_plugin(self):
        catalog = load(ROOT / ".agents" / "plugins" / "marketplace.json")
        self.assertEqual(len(catalog["plugins"]), 1)
        entry = catalog["plugins"][0]
        self.assertEqual(entry["name"], self.manifest["name"])
        self.assertEqual(entry["source"], {"source": "local", "path": "./"})


class SkillTest(unittest.TestCase):
    def setUp(self):
        self.skills = {directory.name: read_skill(directory) for directory in skill_directories()}

    def test_every_skill_directory_holds_a_skill(self):
        self.assertTrue(self.skills)
        self.assertEqual([entry.name for entry in SKILLS.iterdir() if not entry.is_dir() and entry.name not in IGNORED_NAMES], [])

    def test_the_frontmatter_follows_the_agent_skills_format(self):
        for directory, (fields, _) in self.skills.items():
            self.assertEqual(set(fields) - SKILL_FIELDS, set(), directory)
            self.assertEqual(fields["name"], directory)
            self.assertLessEqual(len(fields["name"]), 64, directory)
            self.assertRegex(fields["name"], rf"\A{SKILL_NAME.pattern}\Z")
            self.assertTrue(1 <= len(fields["description"]) <= 1024, directory)
            self.assertLessEqual(len(fields.get("compatibility", "")), 500, directory)

    def test_a_skill_names_only_tools_the_server_offers(self):
        for directory, (fields, body) in self.skills.items():
            for tool in fields.get("metadata", {}).get(TOOL_REFERENCES, "").split():
                self.assertIn(tool, SERVER_TOOLS, directory)
                self.assertIn(f"`{tool}`", body, f"{directory} declares {tool} and never explains it")

    def test_every_tool_the_server_offers_is_taught_by_a_skill(self):
        taught = set()
        for fields, _ in self.skills.values():
            taught.update(fields.get("metadata", {}).get(TOOL_REFERENCES, "").split())
        self.assertEqual(taught, SERVER_TOOLS)

    def test_a_tool_named_in_a_skill_body_is_one_the_server_offers(self):
        # Catches a renamed or invented tool: anything written like a tool
        # call name that the server does not have.
        named = re.compile(
            r"`((?:generate|post|schedule|cancel|list|get|delete|update|create|charge|pay|buy|refund"
            r"|publish|upload|send|remove|set|read|search)_[a-z_]+)`"
        )
        for path in SKILLS.rglob("*.md"):
            for tool in named.findall(path.read_text(encoding="utf-8")):
                self.assertIn(tool, SERVER_TOOLS, path.relative_to(ROOT))

    def test_a_document_hides_nothing_and_runs_nothing(self):
        # A skill is read by other people's agents. Nothing in it may be
        # invisible to a person reviewing it, and nothing may run a command.
        for path in text_files():
            text = path.read_text(encoding="utf-8")
            where = str(path.relative_to(ROOT))
            # Format, private-use and unassigned characters, and combining
            # marks such as variation selectors, do not show on screen.
            hidden = sorted({f"U+{ord(char):04X}" for char in text if unicodedata.category(char) in HIDDEN_CATEGORIES})
            self.assertEqual(hidden, [], where)
            if path.suffix != ".md":
                continue
            # A rendered page drops HTML and link-reference comments, but an
            # agent still reads them.
            self.assertNotRegex(text, r"<[A-Za-z!/]", where)
            self.assertNotRegex(text, r"(?m)^\s*\[[^\]\n]*\]:\s*(?:#|<>)", where)
            self.assertNotRegex(text, r"!`", where)


class CommandTest(unittest.TestCase):
    """The commands a skill may ask the agent to run: prepare a photo, and send a file to Autoke."""

    def commands(self):
        # Skills are what an agent acts on. The README's install commands are for a person.
        for path in sorted(SKILLS.rglob("*.md")):
            text = path.read_text(encoding="utf-8")
            for block in re.findall(r"(?ms)^```sh\n(.*?)^```", text):
                yield str(path.relative_to(ROOT)), block.replace("\\\n", " ")

    def test_a_command_only_prepares_a_photo_or_sends_a_file_to_an_upload_address(self):
        found = False
        for where, block in self.commands():
            for line in filter(None, (line.strip() for line in block.split("\n"))):
                found = True
                self.assertTrue(any(re.fullmatch(allowed, line) for allowed in SKILL_COMMANDS), f"{where}: {line}")
        self.assertTrue(found)

    def test_a_command_carries_no_key(self):
        for where, block in self.commands():
            self.assertNotRegex(block, r"(?i)authorization|bearer|api[_-]?key|\$\{?[A-Z_]*KEY", where)
            self.assertNotRegex(block, r"(?:\s-v\b|--verbose|--trace)", where)


class LinkTest(unittest.TestCase):
    def test_every_link_is_https_on_a_known_host_or_a_file_in_the_package(self):
        for path in package_files():
            if path.suffix not in {".md", ".json"} and path.name != "LICENSE":
                continue
            for target in sorted(links_in(path)):
                where = f"{target} in {path.relative_to(ROOT)}"
                if target.startswith("mailto:"):
                    self.assertIn(target[len("mailto:"):], MAIL_ADDRESSES, where)
                elif "://" in target:
                    address = urlsplit(target)
                    self.assertEqual(address.scheme, "https", where)
                    self.assertIn(address.hostname, LINK_HOSTS, where)
                    self.assertIsNone(address.username, where)
                    self.assertIsNone(address.port, where)
                    allowed = LINK_PATHS.get(address.hostname)
                    if allowed:
                        ours = any(address.path == prefix.rstrip("/") or address.path.startswith(prefix) for prefix in allowed)
                        self.assertTrue(ours, where)
                elif target.startswith("//"):
                    self.fail(f"{where} has no scheme")
                elif not target.startswith("#"):
                    resolved = (path.parent / target.split("#")[0]).resolve()
                    self.assertTrue(resolved.is_relative_to(ROOT), where)
                    self.assertTrue(resolved.exists(), where)


class IconTest(unittest.TestCase):
    def test_the_icon_is_a_512_pixel_png(self):
        data = (ROOT / "assets" / "icon.png").read_bytes()
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">II", data[16:24]), (512, 512))
        self.assertLess(len(data), 512 * 1024)


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        folder = ROOT / ".github" / "workflows"
        self.workflows = sorted([*folder.glob("*.yml"), *folder.glob("*.yaml")])

    def test_every_action_is_pinned_to_a_commit(self):
        self.assertTrue(self.workflows)
        for path in self.workflows:
            for reference in re.findall(r"uses:\s*(\S+)", path.read_text(encoding="utf-8")):
                self.assertRegex(reference, r"\A[\w.-]+/[\w./-]+@[0-9a-f]{40}\Z", path.name)

    def test_a_workflow_can_only_read_the_repository(self):
        for path in self.workflows:
            text = path.read_text(encoding="utf-8")
            self.assertRegex(text, r"(?m)^permissions:\n  contents: read\n(?!  )", path.name)
            self.assertEqual(text.count("permissions:"), 1, path.name)
            self.assertNotIn("pull_request_target", text, path.name)
            self.assertNotRegex(text, r"secrets\s*[.\[]", path.name)
            self.assertNotIn("id-token", text, path.name)

    def test_a_workflow_runs_only_the_checks(self):
        for path in self.workflows:
            commands = re.findall(r"(?m)^\s*-?\s*run:\s*(.+)$", path.read_text(encoding="utf-8"))
            self.assertEqual(commands, [CHECK_COMMAND], path.name)

    def test_caches_from_running_the_checks_stay_out_of_the_repository(self):
        ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").split()
        self.assertIn("__pycache__/", ignored)
        self.assertIn(".DS_Store", ignored)


if __name__ == "__main__":
    unittest.main()
