from pathlib import Path
import hashlib,shutil

root=Path(__file__).resolve().parent
apk=root/'ARISE-1GB.apk'
with (root/'signed-shell.bin').open('rb') as shell,apk.open('wb') as dest:
    for name,size in [('coast',11833412),('drive',60),('dusk',60)]:
        dest.write(shell.read(size))
        with (root/'build'/'audio'/(name+'.wav')).open('rb') as music:
            shutil.copyfileobj(music,dest,1024*1024)
    shutil.copyfileobj(shell,dest)
with apk.open('rb') as file:
    digest=hashlib.file_digest(file,'sha256').hexdigest()
print('Result',apk.stat().st_size,digest)
if digest!='85c689512215090e1a11a2f31bb1340ffefa99f04e5dc35bf2af2457467e28d7':
    raise SystemExit('APK checksum mismatch. Upload cancelled.')

