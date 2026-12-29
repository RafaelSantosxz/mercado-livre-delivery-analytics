"""Download only the documented official monthly exports. No publishing or upload."""
from pathlib import Path
import argparse, hashlib, urllib.request, zipfile, tempfile, shutil
from pipeline import CATALOG, read_month, require

DIGEST = {
 '2026-08':'f21f7cf222507df335eae3f20a46fae6c34e5c66cf8ad27a4852b668e4967c50',
 '2026-09':'6ab18defffa6fed60a2bcd43298abb6a3a34f34f968e2e0f54d71d3e2d04de95',
}
def download(month,target):
    target.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='consumidor_') as temp:
        base=Path(temp);zfile=base/(month+'.zip');csv=base/(month+'.csv')
        with urllib.request.urlopen(CATALOG[month],timeout=120) as r,zfile.open('wb') as f:
            shutil.copyfileobj(r,f)
        digest=hashlib.sha256(zfile.read_bytes()).hexdigest()
        require(digest==DIGEST[month],f'Arquivo {month} mudou desde a captura. Revise antes de aceitar: {digest}')
        with zipfile.ZipFile(zfile) as z:
            require(z.testzip() is None,'ZIP com CRC inválido')
            expected=f'finalizadas_{month}.csv'
            require(z.namelist()==[expected],'Conteúdo ZIP mudou')
            with z.open(expected) as inp,csv.open('wb') as out:shutil.copyfileobj(inp,out)
        _,_,audit=read_month(csv)
        for f in [zfile,csv]:
            dest=target/f.name
            if dest.exists():
                require(hashlib.sha256(dest.read_bytes()).digest()==hashlib.sha256(f.read_bytes()).digest(),'Arquivo local diferente; não sobrescrito: '+str(dest))
            else:shutil.copy2(f,dest)
        print(month,'OK',audit['linhas_origem'],'linhas; SHA-256 ZIP',digest)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--dados',type=Path,default=Path(__file__).resolve().parent/'dados')
    parser.add_argument('--mes',choices=list(CATALOG),action='append')
    a=parser.parse_args()
    for m in a.mes or CATALOG:download(m,a.dados)
