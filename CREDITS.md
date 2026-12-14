# Credits and redistribution notes

This is an unofficial Windows Phone port. It is not endorsed by Toby Fox,
Microsoft, Nokia, YoYo Games or the upstream projects.

| Component | Credit | License / source |
| --- | --- | --- |
| Windows Phone adaptation, device testing and project coordination | Daniel | Port changes distributed under AGPL-3.0 with Butterscotch |
| Coding assistance | ChatGPT / OpenAI (optional acknowledgement) | Assistance does not replace upstream credits or licenses |
| Butterscotch runner | MrPowerGamerBR and all Butterscotch contributors | AGPL-3.0; https://github.com/ButterscotchRunner/Butterscotch |
| SDL 2.0.8 | Sam Lantinga and SDL contributors | zlib license; modified source included, including WASAPI and orientation changes |
| ANGLE 2.1.10 for Windows Store / Phone | The ANGLE Project Authors and Microsoft | BSD-style license; original LICENSE, AUTHORS and CONTRIBUTORS included |
| miniaudio | David Reid and contributors | MIT-0 / public-domain choice; see header |
| stb_image, stb_vorbis and stb_ds | Sean Barrett and contributors | MIT / public-domain choice; see each header |
| miniz | Rich Geldreich, RAD Game Tools, Valve and contributors | MIT; see vendor/miniz/LICENSE |
| bzip2 1.0.8 | Julian Seward | bzip2 license; see vendor/bzip2/LICENSE |
| glad / Khronos headers | David Herberth and Khronos contributors | See included glad license and header notices |
| printf compatibility implementation | Eyal Rozenberg, Marco Paland and contributors | MIT; full notice in compat/stdio/printf.c |
| MD5 | RSA Data Security, Inc. | Derived from the RSA Data Security, Inc. MD5 Message-Digest Algorithm; see source notice |
| SHA-1 | Steve Reid | Public domain; see source notice |
| Base64 | WEI Zhicheng | Public domain; see source notice |
| Selawik font 1.01 | Microsoft Corporation | SIL Open Font License 1.1; font and license included |
| JetBrains Mono fallback font | JetBrains and contributors | SIL Open Font License 1.1; see src/default_font/OFL.txt |
| Packager executable | Python, Tcl/Tk, PyInstaller and their contributors | Original license notices included in the builder bundle |
| Local certificate creation | The cryptography developers, CFFI, pycparser and OpenSSL contributors | Bundled license notices; signing uses Windows APIs and does not require a signing service |
| Development-time data inspection and early touch patching | UndertaleModTool / UnderminersTeam and contributors | https://github.com/UnderminersTeam/UndertaleModTool ; the public builder does not require or bundle it |

Other upstream code in the complete source tree retains its own notices, even
when it is not selected by this Phone build. Preserve them when redistributing.
The license text in each component is authoritative.

## Game content (not supplied)

UNDERTALE belongs to Toby Fox and its contributors; artwork includes work by
Temmie Chang. Give them credit for the game, music and art. Users must supply
their own purchased PC game files. This project's license grants no rights to
redistribute UNDERTALE, its translations, music, original console borders or
other proprietary assets. Attribution alone is not permission to redistribute.

The public archives contain no data.win, OGG music, save files, original console
border images, GameMaker runner, SDK, Microsoft compiler, signing private key or
Windows font atlas. Optional border images must be supplied separately by the
user. The Selawik bitmap atlas replaces the earlier personal-build Segoe UI atlas.

## Source distribution

Butterscotch's AGPL license applies to the runner and this fork's changes; it
does not relicense the proprietary game data. When sharing the builder binary,
keep its accompanying full source archive, notices and licenses available to
recipients. The builder distribution includes that source archive directly.
The source bundle includes the modified SDL tree and the ANGLE source matching
the package's ANGLE.githash.txt, plus build and packaging scripts.

Microsoft SDKs, MSVC and Phone runtime dependencies must be obtained and used
under their own terms. They are not included here. No claim is made that this
archive alone resolves every legal question for every jurisdiction or use.
