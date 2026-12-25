"""The platform file used for building is older than the "density" flag of configChanges (API 24): switch that bit on in the compiled manifest."""
import sys,zipfile,struct
a,b=sys.argv[1:]; i=zipfile.ZipFile(a); o=zipfile.ZipFile(b,'w')
for e in i.infolist():
    d=i.read(e)
    if e.filename=='AndroidManifest.xml':
        k=struct.pack('<I',0x40002ffc); assert d.count(k)>=1,'flags not found'; d=d.replace(k,struct.pack('<I',0x40003ffc))
    o.writestr(e,d,e.compress_type)
o.close()
