# Publishing on the KDE Store

`python3 tools/store.py` writes one folder per listing in `dist/store/`, in upload
order: the file, its pictures and the text (`listing.txt`).

1. Upload folders 01 to 17, and 22 to 24 (Kvantum, sounds, login). After each one, write the number from its address
   (`store.kde.org/p/1234567`) in `ids.json` under the folder name without its
   number, for example `"colors": 1234567`.
2. Run `python3 tools/store.py` again: the global themes now name those listings
   as dependencies, and Plasma downloads them by itself.
3. Upload folders 18 to 21, the global themes.
   Their text links to every part, so it also needs the numbers.

For an update, raise `VERSION`, run the tool and replace the files; the numbers stay.
The key sound switch is not on the store: it is useless without `keys/install.sh`.
