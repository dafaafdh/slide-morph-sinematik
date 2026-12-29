"""Animasi dalam slide. Semua mulai sendiri begitu transisi selesai (withEffect), jadi penyaji tidak perlu klik tambahan."""
from lxml import etree

NS = 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'


class Animasi:
    def __init__(self, s): self.s, self.n, self.e = s, 4, []
    def _id(self): self.n += 1; return self.n
    def _efek(self, atr, isi, tunda):
        self.e.append(f'<p:par><p:cTn id="{self._id()}" {atr} nodeType="withEffect"><p:stCondLst><p:cond delay="{int(tunda)}"/></p:stCondLst><p:childTnLst>{isi}</p:childTnLst></p:cTn></p:par>')
    def _bhv(self, q, dur, nama=""):
        at = "".join(f"<p:attrName>{n}</p:attrName>" for n in nama.split())
        return f'<p:cBhvr><p:cTn id="{self._id()}" dur="{int(dur)}" fill="hold"/><p:tgtEl><p:spTgt spid="{q.shape_id}"/></p:tgtEl>'+(f"<p:attrNameLst>{at}</p:attrNameLst>" if at else "")+"</p:cBhvr>"
    def _tampil(self, q):
        return f'<p:set><p:cBhvr><p:cTn id="{self._id()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{q.shape_id}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>'

    def gerak(self, q, dx, dy, dur, tunda=0, ulang=True):
        """Bergeser dx, dy inci. Bila diulang: bolak-balik dengan percepatan halus, terasa melayang."""
        a = 'repeatCount="indefinite" autoRev="1" accel="50000" decel="50000"' if ulang else 'accel="10000" decel="60000"'
        self._efek(f'presetID="0" presetClass="path" presetSubtype="0" {a} fill="hold"', f'<p:animMotion origin="layout" path="M 0 0 L {dx/13.333:.5f} {dy/7.5:.5f}" pathEditMode="relative" ptsTypes="AA">{self._bhv(q, dur, "ppt_x ppt_y")}</p:animMotion>', tunda)
    def denyut(self, q, besar=106, tunda=0, dur=260):
        """Membesar sebentar lalu kembali: menandai benda penting saat tiba."""
        self._efek('presetID="6" presetClass="emph" presetSubtype="0" autoRev="1" decel="60000" fill="hold"', f'<p:animScale>{self._bhv(q, dur)}<p:by x="{besar*1000}" y="{besar*1000}"/></p:animScale>', tunda)
    def goyang(self, q, derajat=2.2, dur=2300, tunda=0):
        self._efek('presetID="8" presetClass="emph" presetSubtype="0" repeatCount="indefinite" autoRev="1" accel="50000" decel="50000" fill="hold"', f'<p:animRot by="{int(derajat*60000)}">{self._bhv(q, dur, "r")}</p:animRot>', tunda)
    def muncul(self, q, tunda=0, dur=420):
        """Membesar dari 60% ke 105% lalu 100%, sambil memudar masuk."""
        o = self._tampil(q)
        for n in ("ppt_w", "ppt_h"):
            tav = "".join(f'<p:tav tm="{t}"><p:val><p:strVal val="#{n}{k}"/></p:val></p:tav>' for t, k in ((0, "*0.6"), (65000, "*1.05"), (100000, "")))
            o += f'<p:anim calcmode="lin" valueType="num">{self._bhv(q, dur, n)}<p:tavLst>{tav}</p:tavLst></p:anim>'
        o += f'<p:animEffect transition="in" filter="fade">{self._bhv(q, dur*.7)}</p:animEffect>'
        self._efek('presetID="53" presetClass="entr" presetSubtype="16" decel="50000" fill="hold"', o, tunda)
    def sapu(self, q, arah="left", tunda=0, dur=450):
        """Tersingkap dari satu sisi: untuk grafik dan panah alur."""
        self._efek('presetID="22" presetClass="entr" presetSubtype="8" fill="hold"', self._tampil(q)+f'<p:animEffect transition="in" filter="wipe({arah})">{self._bhv(q, dur)}</p:animEffect>', tunda)

    def pasang(self):
        if not self.e: return
        self.s._element.append(etree.fromstring(f'''<p:timing {NS}><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst><p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst><p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{"".join(self.e)}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>'''))
