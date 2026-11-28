import base64
import gzip
import zlib
import requests
import re

def encGDLVL(input: bytes):
    return gzip.compress(base64.b64encode(input, altchars=b'-_'))

def decGDLVL(input: bytes):
    return gzip.decompress(base64.b64decode(input, altchars=b'-_')).decode()

def decLibrary(input: bytes):
    return zlib.decompress(base64.b64decode(input, altchars=b'-_')).decode()

# --- MUSIC LIBRARY ---
print(f"Fetching music library...")
r1 = requests.get("https://geometrydashfiles.b-cdn.net/music/musiclibrary_02.dat")
r1.raise_for_status()

rawLibrary = decLibrary(r1.content)

library = {}

library['version'] = rawLibrary.split("|")[0]
print(f"Music Library Version: {library['version']}")

print("Processing...")
library['songs'] = []
for item in rawLibrary.split("|")[2].split(';'):
    library['songs'].append(item.split(",")[0])

print(f"Processed {len(library['songs'])} songs successfully.\n")

# --- SFX LIBRARY ---
print(f"Fetching SFX library...")
r2 = requests.get("https://geometrydashfiles.b-cdn.net/sfx/sfxlibrary.dat")
r2.raise_for_status()

rawSfxLib = decLibrary(r2.content)

sfxLibrary = {}
sfxLibrary['version'] = base64.b64decode(rawSfxLib.split("|")[2].encode(), altchars='-_').decode().split(',')[0]
print(f"SFX Library Version: {sfxLibrary['version']}")

print("Processing...")
sfxLibrary['files'] = []
for item in rawSfxLib.split("|")[0].split(';'):
    if item.strip() != '': # thank you robtop for that ONE blank entry
        if item.split(",")[2] == '0':
            sfxLibrary['files'].append(item.split(",")[0])
print(f"Processed {len(sfxLibrary['files'])} sound effects successfully.\n")

# --- K104 AND K105 ---
print(f"Inserting music and SFX into a GD Level...")

k104 = f"<k>k104</k><s>{','.join(library['songs'])}</s>"
k105 = f"<k>k105</k><s>{','.join(sfxLibrary['files'])}</s>"

lvl = f"""<?xml version="1.0"?><plist version="1.0" gjver="2.0"><dict><k>kCEK</k><i>4</i><k>k2</k><s>entire library lvl</s><k>k4</k><s>H4sIAAAAAAAAE6VRSW7DMAz8kBpw9YKih7whD-Cpp3whyNtLalS0BezUQQyYA3GGQ1K6XnRpHEYhweKhIe7BDBAAkhZvHFMwEcUcHOwVlqBYgm8c3YLkmAW_brFuWpQGBYdMJKp-y-ipK8nz6x626cFaC1XUHv9ZyHcXqjkkT4fuZdq1efKCt5Zq1zNrowIHTABrt0-ljzud-J5nZOceZShx4qXgoiu4HuHYibP1CJYJIqgEMoFC5sYlpw6Oky9IDmCAdJhGOawVnIJTzGuQGDqYo3xwGF8VBQbAaoruira5WgGPDVEuYxWGGThH0pF0rOnaKtYM-NIqBe81cE47edMe2fMfWZE_2ZZt6gG_a7SztMN2x3mHXB-Q6LpH-m7TNW8vrX_zNWSK8h0yrFLS_PLFjSplVZ0xb-iUBVTw42QHnOyR0xdkyoJASwUAAA==</s><k>k101</k><s>0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0</s><k>k13</k><t /><k>k21</k><i>2</i><k>k80</k><i>23</i><k>k156</k><s>1,1,1,0,4,2,0,0,0,3525,0,0,0,2,0,3,0,2,44,2,1795906350,0,0</s><k>k50</k><i>51</i><k>k48</k><i>9</i>{k104}{k105}<k>kI1</k><r>136.679</r><k>kI2</k><r>64</r><k>kI3</k><r>0.6</r><k>kI4</k><i>1</i><k>kI5</k><i>12</i><k>kI6</k><d><k>0</k><s>0</s><k>1</k><s>0</s><k>2</k><s>0</s><k>3</k><s>0</s><k>4</k><s>0</s><k>5</k><s>1</s><k>6</k><s>0</s><k>7</k><s>0</s><k>8</k><s>0</s><k>9</k><s>0</s><k>10</k><s>0</s><k>11</k><s>0</s><k>12</k><s>1</s><k>13</k><s>0</s></d></dict></plist>"""

# --- LEVEL STRING MANIPULATION ---
levelStringRaw = re.search(r'<k>k4</k><s>(.*?)</s>', lvl).group(1)
levelStringPadded = levelStringRaw + "=" * (-len(levelStringRaw) % 4) # ROBTOP WHY DOES GD USE NO PADDING ANYWHERE
levelString = gzip.decompress(base64.b64decode(levelStringPadded.encode(), altchars=b'-_')).decode()

startString = levelString.split(";")[0]
objectString = ";".join(levelString.split(";")[1:])

finalString = "1,1,2,165,3,165,155,1;1,1,2,225,3,165,155,1,21,1004;1,1,2,135,3,105,155,1,21,1004;1,1,2,165,3,75,155,1,21,1004;1,1,2,195,3,75,155,1,21,1004;1,1,2,225,3,75,155,1,21,1004;1,1,2,255,3,105,155,1,21,1004;"

for songID in library['songs']:
    finalString += f"1,1934,2,15,3,105,155,2,13,1,36,1,392,{songID},406,1,421,1,422,0.5,10,0.5;"

for sfxID in sfxLibrary['files']:
    finalString += f"1,3602,2,15,3,105,155,2,13,1,36,1,392,{songID},406,1,421,1,422,0.5,10,0.5;"

lvl = lvl.replace(levelStringRaw, startString + ";" + finalString)

# --- SAVE ---
print(f"Inserted.")

filename = input("Save as: ")
if not filename.endswith(".gdlvl"):
    filename += ".gdlvl"
open(filename, 'w').write(lvl) # write the unencoded GDLVL because the game allows it + less processing power yay
print(f"Saved to '{filename}'.")