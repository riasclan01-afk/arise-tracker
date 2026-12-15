from pathlib import Path
import hashlib,shutil

root=Path(__file__).resolve().parent
apk=root/'ARISE-1GB.apk'
with (root/'signed-shell.bin').open('rb') as shell,apk.open('wb') as dest:
    for name,size in [('coast',210328),('drive',60),('dusk',60)]:
        dest.write(shell.read(size))
        with (root/'build'/'audio'/(name+'.wav')).open('rb') as music:
            shutil.copyfileobj(music,dest,1024*1024)
    shutil.copyfileobj(shell,dest)
with apk.open('rb') as file:
    digest=hashlib.file_digest(file,'sha256').hexdigest()
print('Result',apk.stat().st_size,digest)
if digest!='6deeca80602dcbcacb92eac6a9cc66af24c2bd1b16c6d0fa889e98517e7ae989':
    raise SystemExit('APK checksum mismatch. Upload cancelled.')

