# Fusionne le masque de dorure (PDF gris, noir = dorure) sur le recto, en couleur spéciale « foil »
# (Separation, valeur de remplacement 100 % cyan) et en surimpression — consigne Onlineprinters.
import re, sys
from pypdf import PdfReader, PdfWriter
from pypdf.generic import (ArrayObject, BooleanObject, DecodedStreamObject, DictionaryObject, FloatObject,
                           NameObject, NumberObject)
art, mask, out = sys.argv[1:4]
A = PdfReader(art); MW = PdfWriter(clone_from=mask)
mp = MW.pages[0]
c = mp.get_contents().get_data().decode('latin1')
vals = set(re.findall(r'(?m)^([\d.]+) [gG]$', c))
assert vals <= {'0', '1'}, vals
c = re.sub(r'(?m)^1 g\n[-\d. ]+ re\nf\n', '', c)            # fond blanc éventuel
assert not re.search(r'(?m)^1 [gG]$', c), 'blanc restant dans le masque'
c = re.sub(r'(?m)^0 g$', '/CSfoil cs 1 scn', c)
c = re.sub(r'(?m)^0 G$', '/CSfoil CS 1 SCN', c)
c = re.sub(r'(?m) gs$', ' gs /GSfoil gs', c)                # la surimpression survit aux autres états graphiques
c = 'q /GSfoil gs\n' + c + '\nQ\n'
w = PdfWriter(); w.append(A)
stream = DecodedStreamObject(); stream.set_data(c.encode('latin1'))
mp.replace_contents(stream)
res = mp['/Resources'].get_object()
fn = DictionaryObject({NameObject('/FunctionType'): NumberObject(2), NameObject('/Domain'): ArrayObject([FloatObject(0), FloatObject(1)]),
                       NameObject('/C0'): ArrayObject([FloatObject(0)] * 4), NameObject('/C1'): ArrayObject([FloatObject(1), FloatObject(0), FloatObject(0), FloatObject(0)]),
                       NameObject('/N'): NumberObject(1)})
cs = ArrayObject([NameObject('/Separation'), NameObject('/foil'), NameObject('/DeviceCMYK'), MW._add_object(fn)])
res[NameObject('/ColorSpace')] = DictionaryObject({NameObject('/CSfoil'): cs})
eg = res['/ExtGState'].get_object() if '/ExtGState' in res else DictionaryObject()
eg[NameObject('/GSfoil')] = DictionaryObject({NameObject('/Type'): NameObject('/ExtGState'), NameObject('/OP'): BooleanObject(True),
                                             NameObject('/op'): BooleanObject(True), NameObject('/OPM'): NumberObject(1)})
res[NameObject('/ExtGState')] = eg
w.pages[0].merge_page(mp)
w.add_metadata({'/Title': "Carte A5 L'instant Gourmand — dorure à chaud (couleur spéciale foil)"})
w.write(out)
print('ok')
