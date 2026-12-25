"""Moves stored libraries to 16 KB boundaries inside the package (older zipalign only knows 4 KB): pads the entry's extra field."""
import sys,struct,zipfile
a,b=sys.argv[1:];i=zipfile.ZipFile(a);o=open(b,'wb');z=zipfile.ZipFile(o,'w')
for e in i.infolist():
    d=i.read(e);n=zipfile.ZipInfo(e.filename,(2026,12,25,0,0,0));n.compress_type=e.compress_type;n.external_attr=e.external_attr
    if e.compress_type==0:
        al=16384 if e.filename.endswith('.so') else 4;at=o.tell()+30+len(e.filename.encode());pad=-(at)%al
        while pad<6:pad+=al
        n.extra=struct.pack('<HHH',0xd935,pad-4,al)+b'\0'*(pad-6)  # the signer reads the wanted boundary from here and keeps to it
    z.writestr(n,d)
z.close();o.close()
for e in zipfile.ZipFile(b).infolist():
    if e.compress_type==0:
        f=open(b,'rb');f.seek(e.header_offset+26);x,y=struct.unpack('<HH',f.read(4));at=e.header_offset+30+x+y;assert at%(16384 if e.filename.endswith('.so') else 4)==0,(e.filename,at)
