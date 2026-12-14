"""Build a dependency-free VSIX from the compiler and its token registry."""
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDITOR = ROOT / "editors/vscode"
meta = json.loads((EDITOR / "package.json").read_text(encoding="utf-8"))
tokens = json.loads((ROOT / "TOKENS.json").read_text(encoding="utf-8"))
patterns = [
    {"name":"comment.line.double-slash.meowpp","match":"//.*$"},
    {"name":"comment.block.meowpp","begin":r"/\*","end":r"\*/"},
    {"name":"meta.preprocessor.meowpp","match":r"^\s*#.*$"},
]
for quote in ['"', "'"]:
    patterns.append({"name":"string.quoted.meowpp","begin":quote,"end":quote,
                     "patterns":[{"name":"constant.character.escape", "match":r"\\."}]})
ident = r"[A-Za-z0-9_㐀-鿿]"
for cat in ("sealed", "structure", "operator", "comparison", "library", "keyword"):
    words = [t["spelling"] for t in tokens if ("sealed" if t["reserved_prefix"] else t["category"]) == cat]
    expr = "(?:" + "|".join(map(re.escape,sorted(words,key=len,reverse=True))) + ")"
    if cat == "structure":
        expr += "+"
    if cat != "sealed":
        expr += "(?!" + ident + ")"
    scope = {"structure":"keyword.control", "library":"support.function", "keyword":"keyword.control"}.get(cat,"keyword.operator")
    patterns.append({"name":scope+".meowpp","match":expr})
patterns.extend([{"name":"variable.other.meowpp","match":r"[A-Za-z_㐀-鿿]"+ident+"*"},
                 {"name":"constant.numeric.meowpp","match":r"\d+(?:\.\d+)?"}])
grammar = {"scopeName":"source.meowpp","patterns":patterns}
manifest = """<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
<Metadata>
<Identity Language="en-US" Id="{name}" Version="{version}" Publisher="{publisher}"/>
<DisplayName>{displayName}</DisplayName><Description xml:space="preserve">{description}</Description>
<Categories>Programming Languages</Categories>
<Properties><Property Id="Microsoft.VisualStudio.Code.Engine" Value="{engines[vscode]}"/></Properties>
</Metadata>
<Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation><Dependencies/>
<Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/><Asset Type="Microsoft.VisualStudio.Services.Icons.Default" Path="extension/icon.png" Addressable="true"/></Assets>
</PackageManifest>""".format(**meta)
types = '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">' + ''.join(
    f'<Default Extension="{ext}" ContentType="{mime}"/>' for ext,mime in
    {"svg":"image/svg+xml","png":"image/png","json":"application/json","js":"application/javascript","py":"text/plain","txt":"text/plain","vsixmanifest":"text/xml"}.items()) + '</Types>'
output = ROOT / "dist" / ("meowplusplus-" + meta["version"] + ".vsix")
output.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(output,"w",zipfile.ZIP_DEFLATED) as z:
    z.writestr("extension.vsixmanifest",manifest)
    z.writestr("[Content_Types].xml",types)
    z.writestr("extension/grammar.json",json.dumps(grammar,ensure_ascii=False))
    for name in ("icon.png","file.svg","extension.js","check.py","language.json","package.json"):
        z.write(EDITOR/name,"extension/"+name)
    for name in ("tools/run_meow.py","meowc.py","TOKENS.json"):
        z.write(ROOT/name,"extension/"+name)
    z.write(ROOT/"LICENSE","extension/LICENSE.txt")
print(output)
