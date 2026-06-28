# -*- coding: utf-8 -*-
"""Solucion paso a paso de la viga empotrada (cilindro) - Figura 3.
Genera un PDF con las preguntas a)-e)."""
import math
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, HRFlowable)
from reportlab.platypus.flowables import Flowable

# ----------------------------------------------------------------------------
# DATOS Y CALCULOS
# ----------------------------------------------------------------------------
F1 = 1.0e4        # N  (vertical, -y)
F2 = 8000.0       # N  (horizontal, -z)
D  = 0.08         # m
L  = 1.0          # m
h  = 0.20         # m
E  = 200e9        # Pa (no requerido en a-e)
s0 = 250e6        # Pa (limite de fluencia)
R  = D/2.0

# Propiedades de seccion (circular maciza)
I  = math.pi*D**4/64.0        # inercia
J  = math.pi*D**4/32.0        # polar
W  = math.pi*D**3/32.0        # modulo resistente a flexion = I/R
Wt = math.pi*D**3/16.0        # modulo resistente a torsion  = J/R

# (a) Esfuerzos internos en la seccion en A (empotramiento)
N  = 0.0
Vy = F1
Vz = F2
Mz = F1*L          # flexion plano x-y (traccion en fibra superior = A)
My = F2*L          # flexion plano x-z (eje neutro pasa por A)
T  = F2*h          # torsion (Mx)
M_res = math.hypot(My, Mz)
V_res = math.hypot(Vy, Vz)

# (c) Estado de esfuerzos en A (fibra superior, z=0)
sigma = Mz/W                  # normal por flexion (My no aporta en A)
tau   = T/Wt                  # cortante por torsion
# (transversales Vy,Vz dan 0 en A)

# (d) Esfuerzos principales (estado plano: sx=sigma, sy=0, txy=tau)
c   = sigma/2.0
rad = math.hypot(c, tau)
s1  = c + rad
s2  = c - rad
tmax = rad
theta = 0.5*math.degrees(math.atan2(2*tau, sigma))

# (e) Von Mises y factor de seguridad
svm = math.sqrt(sigma**2 + 3*tau**2)
FS  = s0/svm

# ----------------------------------------------------------------------------
# DIAGRAMA
# ----------------------------------------------------------------------------
class Esquema(Flowable):
    def __init__(self, width=170*mm, height=95*mm):
        Flowable.__init__(self); self.width=width; self.height=height
    def draw(self):
        c = self.canv
        ox, oy = 30*mm, 60*mm     # empotramiento (centro del cilindro en la pared)
        Lpx = 78*mm               # largo dibujado del cilindro
        rpx = 9*mm                # radio dibujado
        hpx = 26*mm               # caida vertical dibujada
        # pared
        c.setFillColor(colors.HexColor('#cfe2f3')); c.setStrokeColor(colors.HexColor('#1f4e79'))
        c.setLineWidth(1)
        c.rect(ox-12*mm, oy-30*mm, 12*mm, 60*mm, fill=1, stroke=1)
        # rayado empotramiento
        c.setStrokeColor(colors.HexColor('#1f4e79')); c.setLineWidth(0.5)
        for i in range(13):
            yy = oy-30*mm + i*5*mm
            c.line(ox-12*mm, yy, ox-16*mm, yy-3*mm)
        # cilindro (rectangulo + elipse al extremo)
        c.setFillColor(colors.HexColor('#fde9d9')); c.setStrokeColor(colors.HexColor('#a6611a'))
        c.setLineWidth(1.2)
        c.rect(ox, oy-rpx, Lpx, 2*rpx, fill=1, stroke=1)
        c.ellipse(ox+Lpx-3*mm, oy-rpx, ox+Lpx+3*mm, oy+rpx, fill=1, stroke=1)
        # caida vertical rigida en el extremo
        endx = ox+Lpx
        c.setFillColor(colors.HexColor('#fde9d9'))
        c.rect(endx-rpx*0.7, oy-rpx-hpx, rpx*1.4, hpx+rpx, fill=1, stroke=1)
        c.ellipse(endx-rpx*0.7, oy-rpx-hpx-3*mm, endx+rpx*0.7, oy-rpx-hpx+3*mm, fill=1, stroke=1)
        # punto A (fibra superior en la pared)
        c.setFillColor(colors.red); c.setStrokeColor(colors.red)
        c.circle(ox+1*mm, oy+rpx, 2.0, fill=1, stroke=1)
        c.setFont('Helvetica-Bold', 10); c.setFillColor(colors.red)
        c.drawString(ox-2*mm, oy+rpx+3*mm, 'A')
        # F1 (hacia abajo en el extremo)
        c.setStrokeColor(colors.HexColor('#c00000')); c.setFillColor(colors.HexColor('#c00000')); c.setLineWidth(2)
        fx = endx
        c.line(fx, oy+rpx+2*mm, fx, oy+rpx+20*mm)
        c.line(fx, oy+rpx+2*mm, fx-2.5*mm, oy+rpx+6*mm); c.line(fx, oy+rpx+2*mm, fx+2.5*mm, oy+rpx+6*mm)
        c.setFont('Helvetica-Bold', 9); c.drawString(fx+2*mm, oy+rpx+14*mm, 'F1 = 10^4 N (-y)')
        # F2 (horizontal, direccion z) en el extremo inferior de la caida
        by = oy-rpx-hpx
        c.setStrokeColor(colors.HexColor('#00529b')); c.setFillColor(colors.HexColor('#00529b'))
        c.line(endx, by, endx-22*mm, by-9*mm)
        c.line(endx-22*mm, by-9*mm, endx-16*mm, by-8*mm); c.line(endx-22*mm, by-9*mm, endx-18*mm, by-4*mm)
        c.drawString(endx-30*mm, by-15*mm, 'F2 = 8000 N (dir. z)')
        # cotas L y h
        c.setStrokeColor(colors.black); c.setFillColor(colors.black); c.setLineWidth(0.6)
        yL = oy-rpx-hpx-9*mm
        c.line(ox, yL, endx, yL); c.line(ox, yL-2, ox, yL+2); c.line(endx, yL-2, endx, yL+2)
        c.setFont('Helvetica', 8); c.drawCentredString((ox+endx)/2.0, yL-9, 'L = 1 m')
        xh = endx+rpx+6*mm
        c.line(xh, oy-rpx, xh, by); c.line(xh-2, oy-rpx, xh+2, oy-rpx); c.line(xh-2, by, xh+2, by)
        c.saveState(); c.translate(xh+3, (oy-rpx+by)/2.0); c.rotate(90); c.drawCentredString(0,0,'h = 20 cm'); c.restoreState()
        # ejes
        axx, axy = ox+30*mm, oy+24*mm
        c.setStrokeColor(colors.HexColor('#666666')); c.setLineWidth(1)
        c.line(axx, axy, axx+10*mm, axy); c.line(axx, axy, axx, axy+9*mm); c.line(axx, axy, axx-7*mm, axy-6*mm)
        c.setFillColor(colors.HexColor('#666666')); c.setFont('Helvetica-Oblique', 8)
        c.drawString(axx+10*mm, axy-1, 'x'); c.drawString(axx-1, axy+9*mm, 'y'); c.drawString(axx-10*mm, axy-7*mm, 'z')
        # diametro
        c.setFillColor(colors.HexColor('#a6611a')); c.setFont('Helvetica', 8)
        c.drawString(ox+18*mm, oy+rpx+1*mm, 'D = 8 cm')

# ----------------------------------------------------------------------------
# DOCUMENTO
# ----------------------------------------------------------------------------
styles = getSampleStyleSheet()
H1 = ParagraphStyle('H1', parent=styles['Heading1'], fontSize=14,
                    textColor=colors.HexColor('#1f4e79'), spaceBefore=10, spaceAfter=5)
H2 = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=12,
                    textColor=colors.HexColor('#2e74b5'), spaceBefore=7, spaceAfter=4)
body = ParagraphStyle('body', parent=styles['BodyText'], fontSize=10.2, leading=15,
                      alignment=TA_JUSTIFY, spaceAfter=4)
eq = ParagraphStyle('eq', parent=body, alignment=TA_CENTER, fontSize=10.6, leading=16,
                    spaceBefore=3, spaceAfter=3, backColor=colors.HexColor('#f3f6fb'), borderPadding=4)
small = ParagraphStyle('small', parent=body, fontSize=9, leading=12, textColor=colors.HexColor('#444444'))
title = ParagraphStyle('title', parent=styles['Title'], fontSize=17, textColor=colors.HexColor('#1f4e79'))
subtitle = ParagraphStyle('subtitle', parent=styles['Normal'], fontSize=10.5, alignment=TA_CENTER,
                          textColor=colors.HexColor('#555555'))

story = []
def P_(t, st=body): story.append(Paragraph(t, st))
def sp(hh=6): story.append(Spacer(1, hh))

P_("Viga empotrada (cilindro) sometida a cargas combinadas", title)
P_("Resistencia de Materiales &mdash; Solucion paso a paso (Figura 3)", subtitle)
sp(4); story.append(HRFlowable(width="100%", color=colors.HexColor('#1f4e79'), thickness=1.2)); sp(6)

P_("Datos y modelo", H2)
P_("Cilindro macizo empotrado en la pared (eje <i>x</i>). En el extremo libre baja un brazo rigido de "
   "altura <i>h</i>. El punto A esta en la fibra <b>superior</b> del cilindro, en la seccion del "
   "empotramiento (z = 0, y = +R).", body)
datos = [
    ["F<sub>1</sub> = 10<sup>4</sup> N (vertical, &minus;y)", "F<sub>2</sub> = 8000 N (horizontal, dir. z)"],
    ["D = 8 cm  (R = 4 cm)", "L = 1 m"],
    ["h = 20 cm", "&sigma;<sub>0</sub> = 250 MPa  (E = 200 GPa)"],
]
dt = Table([[Paragraph(c, small) for c in r] for r in datos], colWidths=[84*mm, 84*mm])
dt.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#cccccc')),
    ('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#fafbfd')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
    ('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]))
story.append(dt); sp(6)
story.append(Esquema()); sp(2)
P_("Suposicion de direcciones (coherente con la figura y con que el problema pide esfuerzos normal y de "
   "corte en A): F<sub>1</sub> actua hacia abajo en el extremo del cilindro; F<sub>2</sub> actua horizontal "
   "(direccion z) en el extremo inferior del brazo rigido, a una distancia h del eje &mdash; por eso "
   "genera torsion.", small)
sp(6)

# Propiedades
P_("Propiedades de la seccion circular (D = 8 cm)", H2)
P_("I = &pi;D<sup>4</sup>/64 = %.3e m<sup>4</sup>&nbsp;&nbsp;;&nbsp;&nbsp; J = &pi;D<sup>4</sup>/32 = %.3e m<sup>4</sup>" % (I, J), eq)
P_("W = I/R = &pi;D<sup>3</sup>/32 = %.3e m<sup>3</sup>&nbsp;&nbsp;;&nbsp;&nbsp; W<sub>t</sub> = J/R = &pi;D<sup>3</sup>/16 = %.3e m<sup>3</sup>" % (W, Wt), eq)
sp(4)

# (a)
P_("a) Fuerzas y momentos internos en la seccion que pasa por A", H1)
P_("Se trasladan F<sub>1</sub> y F<sub>2</sub> a la seccion del empotramiento (M = r &times; F). "
   "F<sub>1</sub> en el extremo (L, 0, 0); F<sub>2</sub> en (L, &minus;h, 0).", body)
P_("Fuerzas internas:", body)
P_("N (axial, x) = 0&nbsp;&nbsp;;&nbsp;&nbsp; V<sub>y</sub> = F<sub>1</sub> = %.0f N&nbsp;&nbsp;;&nbsp;&nbsp; V<sub>z</sub> = F<sub>2</sub> = %.0f N" % (Vy, Vz), eq)
P_("Momentos internos:", body)
P_("M<sub>z</sub> = F<sub>1</sub>&middot;L = %.0f N&middot;m  (flexion, plano x-y)" % Mz, eq)
P_("M<sub>y</sub> = F<sub>2</sub>&middot;L = %.0f N&middot;m  (flexion, plano x-z)" % My, eq)
P_("T = M<sub>x</sub> = F<sub>2</sub>&middot;h = %.0f N&middot;m  (torsion)" % T, eq)
P_("Resultantes:&nbsp; M = &radic;(M<sub>y</sub><sup>2</sup>+M<sub>z</sub><sup>2</sup>) = %.0f N&middot;m&nbsp;&nbsp;;&nbsp;&nbsp; V = &radic;(V<sub>y</sub><sup>2</sup>+V<sub>z</sub><sup>2</sup>) = %.0f N" % (M_res, V_res), small)
sp(4)

# (b)
P_("b) Tipo de esfuerzos en el punto A", H1)
P_("El punto A esta en la fibra superior (y = +R, z = 0). Alli:", body)
P_("&bull; <b>Esfuerzo normal por flexion</b> debido a M<sub>z</sub> (traccion en la fibra superior). <b>SI.</b>", body)
P_("&bull; <b>Esfuerzo cortante por torsion</b> debido a T. <b>SI.</b>", body)
P_("&bull; La flexion M<sub>y</sub> <b>no</b> produce esfuerzo en A: su eje neutro (el eje y) pasa por A (&sigma; = M<sub>y</sub>&middot;z/I con z = 0).", body)
P_("&bull; Los cortantes por flexion V<sub>y</sub> y V<sub>z</sub> <b>se anulan</b> en A: el cortante transversal es maximo en el eje neutro y nulo en la fibra extrema (Q = 0).", body)
P_("&bull; No hay esfuerzo axial (N = 0).", body)
P_("Conclusion: en A coexisten un esfuerzo <b>normal</b> (flexion) y uno <b>cortante</b> (torsion) &rarr; estado plano de esfuerzos.", body)
sp(4)

# (c)
P_("c) Estado de esfuerzos en el punto A", H1)
P_("&sigma; = M<sub>z</sub>/W = %.0f / %.3e = <b>%.1f MPa</b>  (traccion)" % (Mz, W, sigma/1e6), eq)
P_("&tau; = T/W<sub>t</sub> = %.0f / %.3e = <b>%.2f MPa</b>" % (T, Wt, tau/1e6), eq)
P_("Estado plano:&nbsp; &sigma;<sub>x</sub> = %.1f MPa,&nbsp; &sigma;<sub>y</sub> = 0,&nbsp; &tau;<sub>xy</sub> = %.2f MPa" % (sigma/1e6, tau/1e6), eq)
sp(4)

# (d)
P_("d) Esfuerzos principales en A", H1)
P_("&sigma;<sub>1,2</sub> = &sigma;<sub>x</sub>/2 &plusmn; &radic;((&sigma;<sub>x</sub>/2)<sup>2</sup> + &tau;<sup>2</sup>)", eq)
P_("&sigma;<sub>1,2</sub> = %.1f &plusmn; &radic;(%.1f<sup>2</sup> + %.2f<sup>2</sup>) = %.1f &plusmn; %.1f" % (c/1e6, c/1e6, tau/1e6, c/1e6, rad/1e6), eq)
P_("<b>&sigma;<sub>1</sub> = %.1f MPa&nbsp;&nbsp;;&nbsp;&nbsp; &sigma;<sub>2</sub> = %.2f MPa</b>" % (s1/1e6, s2/1e6), eq)
P_("Cortante maximo en el plano:&nbsp; &tau;<sub>max</sub> = &radic;((&sigma;<sub>x</sub>/2)<sup>2</sup>+&tau;<sup>2</sup>) = <b>%.1f MPa</b>&nbsp;&nbsp;(orientacion &theta; &asymp; %.1f&deg;)" % (tmax/1e6, theta), eq)
sp(4)

# (e)
P_("e) Criterio de Von Mises y factor de seguridad", H1)
P_("&sigma;<sub>VM</sub> = &radic;(&sigma;<sup>2</sup> + 3&tau;<sup>2</sup>) = &radic;(%.1f<sup>2</sup> + 3&middot;%.2f<sup>2</sup>) = <b>%.1f MPa</b>" % (sigma/1e6, tau/1e6, svm/1e6), eq)
P_("Como &sigma;<sub>VM</sub> = %.1f MPa &lt; &sigma;<sub>0</sub> = 250 MPa, <b>el material NO falla</b>." % (svm/1e6), body)
P_("F.S. = &sigma;<sub>0</sub> / &sigma;<sub>VM</sub> = 250 / %.1f = <b>%.2f</b>" % (svm/1e6, FS), eq)
P_("El factor de seguridad con el que se trabaja es aproximadamente <b>%.2f</b> (&gt; 1, no hay fluencia)." % FS, body)
sp(8)

# Resumen
P_("Resumen de resultados", H1)
res = [["Cantidad","Valor"],
    ["V<sub>y</sub> = F<sub>1</sub>", "%.0f N" % Vy],
    ["V<sub>z</sub> = F<sub>2</sub>", "%.0f N" % Vz],
    ["Flexion M<sub>z</sub> = F<sub>1</sub>L", "%.0f N&middot;m" % Mz],
    ["Flexion M<sub>y</sub> = F<sub>2</sub>L", "%.0f N&middot;m" % My],
    ["Torsion T = F<sub>2</sub>h", "%.0f N&middot;m" % T],
    ["&sigma; (flexion en A)", "%.1f MPa" % (sigma/1e6)],
    ["&tau; (torsion en A)", "%.2f MPa" % (tau/1e6)],
    ["&sigma;<sub>1</sub> / &sigma;<sub>2</sub>", "%.1f / %.2f MPa" % (s1/1e6, s2/1e6)],
    ["&sigma;<sub>VM</sub>", "%.1f MPa" % (svm/1e6)],
    ["Factor de seguridad", "%.2f" % FS]]
rt = Table([[Paragraph(c, small) for c in r] for r in res], colWidths=[95*mm, 73*mm])
rt.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#cccccc')),
    ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#1f4e79')),
    ('BACKGROUND',(0,1),(-1,-1),colors.HexColor('#fafbfd')),
    ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
rt._cellvalues[0] = [Paragraph("<font color='white'><b>%s</b></font>" % c, small) for c in res[0]]
story.append(rt)
sp(6)
P_("Nota: E = 200 GPa no se necesita en a)&ndash;e) (no se pide deformacion). El resultado depende de las "
   "direcciones supuestas para F<sub>1</sub> y F<sub>2</sub>; si difirieran, el procedimiento es identico.", small)

out = "/projects/sandbox/Macanica/Solucion_Viga_Empotrada_Cilindro.pdf"
doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=18*mm, rightMargin=18*mm,
                        topMargin=16*mm, bottomMargin=16*mm, title="Solucion viga empotrada cilindro")
doc.build(story)
print("PDF:", out)
print("Mz=%.0f Nm My=%.0f Nm T=%.0f Nm" % (Mz, My, T))
print("sigma=%.1f MPa tau=%.2f MPa" % (sigma/1e6, tau/1e6))
print("s1=%.1f s2=%.2f svm=%.1f FS=%.3f" % (s1/1e6, s2/1e6, svm/1e6, FS))
