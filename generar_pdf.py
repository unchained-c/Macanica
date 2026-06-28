# -*- coding: utf-8 -*-
"""Genera el PDF con la solucion paso a paso del problema del poste/cartel BTS."""
import math
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, HRFlowable)
from reportlab.platypus.flowables import Flowable

# ----------------------------------------------------------------------------
# 1) CALCULOS
# ----------------------------------------------------------------------------
# Datos
L1 = 4.0          # m
L2 = 2.0          # m
a  = 0.40         # m  (ancho placa)
b  = 0.60         # m  (alto placa)
Dext = 0.12       # m
e  = 0.01         # m
P  = 7.0e3        # Pa
E  = 200e9        # Pa
sigma0 = 200e6    # Pa
nu = 0.3
G  = E/(2*(1+nu)) # Pa

# Fuerza equivalente
Aplaca = a*b
F = P*Aplaca

# Brazos
xc = L2 + a/2.0   # offset horizontal respecto al eje del poste
yc = L1           # altura del centroide (suposicion: brazo en eje medio placa)

# Reacciones en la base
N = 0.0
V = F
Mf = F*yc         # flexion en la base
T  = F*xc         # torsion del poste

# Propiedades de la seccion
Re = Dext/2.0
Ri = Re - e
I  = math.pi/4.0*(Re**4 - Ri**4)
J  = 2*I
W  = I/Re
Wp = J/Re
Area = math.pi*(Re**2 - Ri**2)

# Tensiones
sigma = Mf/W
tau   = T/Wp
tau_v = 2*V/Area  # cortante transversal maximo (eje neutro)

# Combinacion
sig_vm = math.sqrt(sigma**2 + 3*tau**2)
sig_tr = math.sqrt(sigma**2 + 4*tau**2)
FS_vm = sigma0/sig_vm
FS_tr = sigma0/sig_tr

# Deflexion (Castigliano: flexion + torsion)
EI = E*I
GJ = G*J
int_arm_b  = (xc**3 - (xc-L2)**3)/3.0     # integral (2.2-x)^2 dx, 0..2
int_pole_b = L1**3/3.0                     # integral (4-y)^2 dy, 0..4
int_pole_t = xc**2 * L1                    # integral 2.2^2 dy, 0..4
delta_b = F*(int_arm_b + int_pole_b)/EI
delta_t = F*int_pole_t/GJ
delta   = delta_b + delta_t

# ----------------------------------------------------------------------------
# 2) DIAGRAMA ESQUEMATICO
# ----------------------------------------------------------------------------
class Esquema(Flowable):
    def __init__(self, width=170*mm, height=85*mm):
        Flowable.__init__(self)
        self.width = width
        self.height = height

    def draw(self):
        c = self.canv
        # marco de referencia interno
        ox, oy = 35*mm, 12*mm       # origen (base A)
        sc = 13*mm                  # escala (m -> pt aprox)
        # suelo
        c.setStrokeColor(colors.grey)
        c.setLineWidth(1)
        c.line(ox-22*mm, oy, ox+22*mm, oy)
        for i in range(-4, 5):
            c.line(ox + i*5*mm, oy, ox + i*5*mm - 4*mm, oy-4*mm)
        # poste vertical
        c.setStrokeColor(colors.HexColor('#1f4e79'))
        c.setLineWidth(5)
        topx, topy = ox, oy + L1*sc
        c.line(ox, oy, topx, topy)
        # brazo horizontal
        endx, endy = topx + L2*sc, topy
        c.line(topx, topy, endx, endy)
        # placa
        pw, ph = a*sc, b*sc
        c.setFillColor(colors.HexColor('#cfe2f3'))
        c.setStrokeColor(colors.HexColor('#1f4e79'))
        c.setLineWidth(1)
        c.rect(endx, endy-ph/2.0, pw, ph, fill=1, stroke=1)
        # fuerza F (en z, se dibuja saliendo en perspectiva = flecha diagonal)
        c.setStrokeColor(colors.red)
        c.setFillColor(colors.red)
        cx, cy = endx+pw/2.0, endy
        c.setLineWidth(2)
        c.line(cx, cy, cx+16*mm, cy+10*mm)
        c.line(cx+16*mm, cy+10*mm, cx+11*mm, cy+9*mm)
        c.line(cx+16*mm, cy+10*mm, cx+14*mm, cy+5*mm)
        c.setFont('Helvetica-Bold', 9)
        c.drawString(cx+17*mm, cy+10*mm, 'F = P·A (dir. z)')
        # empotramiento
        c.setFillColor(colors.black)
        c.setFont('Helvetica-Bold', 9)
        c.drawString(ox-10*mm, oy-9*mm, 'A (empotrado)')
        # cotas
        c.setStrokeColor(colors.black)
        c.setLineWidth(0.6)
        c.setFont('Helvetica', 8)
        # L1
        xL1 = ox-14*mm
        c.line(xL1, oy, xL1, topy)
        c.line(xL1-2, oy, xL1+2, oy)
        c.line(xL1-2, topy, xL1+2, topy)
        c.saveState(); c.translate(xL1-2, (oy+topy)/2.0); c.rotate(90)
        c.drawCentredString(0, 2, 'L1 = 4 m'); c.restoreState()
        # L2
        yL2 = topy+8*mm
        c.line(topx, yL2, endx, yL2)
        c.line(topx, yL2-2, topx, yL2+2)
        c.line(endx, yL2-2, endx, yL2+2)
        c.drawCentredString((topx+endx)/2.0, yL2+2, 'L2 = 2 m')
        # a
        ya = endy+ph/2.0+4*mm
        c.line(endx, ya, endx+pw, ya)
        c.drawCentredString(endx+pw/2.0, ya+2, 'a = 0,4 m')
        # b
        xb = endx+pw+4*mm
        c.line(xb, endy-ph/2.0, xb, endy+ph/2.0)
        c.saveState(); c.translate(xb+3, endy); c.rotate(90)
        c.drawCentredString(0, 0, 'b = 0,6 m'); c.restoreState()
        c.drawString(endx+2, endy-ph/2.0-9, 'Placa (cartel)')
        # ejes
        axx, axy = ox+30*mm, oy+6*mm
        c.setStrokeColor(colors.HexColor('#666666'))
        c.line(axx, axy, axx+10*mm, axy)      # x
        c.line(axx, axy, axx, axy+10*mm)      # y
        c.line(axx, axy, axx+7*mm, axy+7*mm)  # z
        c.setFillColor(colors.HexColor('#666666'))
        c.setFont('Helvetica-Oblique', 8)
        c.drawString(axx+10*mm, axy-1, 'x')
        c.drawString(axx-1, axy+10*mm, 'y')
        c.drawString(axx+7*mm, axy+7*mm+1, 'z')

# ----------------------------------------------------------------------------
# 3) DOCUMENTO
# ----------------------------------------------------------------------------
styles = getSampleStyleSheet()
H1 = ParagraphStyle('H1', parent=styles['Heading1'], fontSize=15,
                    textColor=colors.HexColor('#1f4e79'), spaceBefore=10, spaceAfter=6)
H2 = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=12,
                    textColor=colors.HexColor('#2e74b5'), spaceBefore=8, spaceAfter=4)
body = ParagraphStyle('body', parent=styles['BodyText'], fontSize=10.2,
                      leading=15, alignment=TA_JUSTIFY, spaceAfter=4)
eq = ParagraphStyle('eq', parent=body, alignment=TA_CENTER, fontSize=10.6,
                    leading=16, spaceBefore=3, spaceAfter=3,
                    backColor=colors.HexColor('#f3f6fb'), borderPadding=4)
small = ParagraphStyle('small', parent=body, fontSize=9, leading=12,
                       textColor=colors.HexColor('#444444'))
title = ParagraphStyle('title', parent=styles['Title'], fontSize=18,
                       textColor=colors.HexColor('#1f4e79'))
subtitle = ParagraphStyle('subtitle', parent=styles['Normal'], fontSize=10.5,
                          alignment=TA_CENTER, textColor=colors.HexColor('#555555'))

story = []
def P_(t, st=body): story.append(Paragraph(t, st))
def sp(h=6): story.append(Spacer(1, h))

P_("Poste tubular de acero con cartel sometido a presion de viento", title)
P_("Resistencia de Materiales &mdash; Solucion paso a paso (Fig. 2)", subtitle)
sp(4)
story.append(HRFlowable(width="100%", color=colors.HexColor('#1f4e79'), thickness=1.2))
sp(6)

# Enunciado / datos
P_("Datos del problema", H2)
P_("Poste de tubo de acero empotrado en el piso, con un brazo horizontal en cuyo extremo "
   "se fija una placa rigida (cartel). El viento produce una presion uniforme <i>P</i> sobre "
   "la placa, en direccion <i>z</i> (perpendicular a la placa).", body)

datos = [
    ["L<sub>1</sub> = 4 m", "L<sub>2</sub> = 2 m", "a = 0,40 m", "b = 0,60 m"],
    ["D<sub>ext</sub> = 12 cm", "e = 1 cm (espesor)", "P = 7&times;10<sup>3</sup> Pa", "&nbsp;"],
    ["E = 200 GPa", "&sigma;<sub>0</sub> = 200 MPa", "&nu; = 0,3 (acero)", "G = E/2(1+&nu;) = %.1f GPa" % (G/1e9)],
]
dt = Table([[Paragraph(c, small) for c in row] for row in datos], colWidths=[42*mm]*4)
dt.setStyle(TableStyle([
    ('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#cccccc')),
    ('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#fafbfd')),
    ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
    ('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3),
]))
story.append(dt)
sp(8)

P_("Modelo estructural", H2)
story.append(Esquema())
sp(2)
P_("El problema se trata como un portico espacial: tramo vertical (poste, eje <i>y</i>) de "
   "longitud L<sub>1</sub> y tramo horizontal (brazo, eje <i>x</i>) de longitud L<sub>2</sub>. "
   "La placa es rigida y transmite la resultante del viento al tubo.", small)
sp(8)

# Paso 1
P_("Paso 1 &mdash; Fuerza puntual equivalente del viento", H1)
P_("Como indica el enunciado, la presion <i>P</i> se reemplaza por su resultante, aplicada en el "
   "centroide de la placa:", body)
P_("F = P &middot; A<sub>placa</sub> = P &middot; (a &middot; b)", eq)
P_("F = 7000 &middot; (0,40 &middot; 0,60) = 7000 &middot; 0,24 = <b>%.0f N</b>  (en direccion <i>z</i>)" % F, eq)
P_("<b>Suposicion de geometria:</b> el brazo se une a la placa a media altura, de modo que el "
   "centroide de la placa queda a una altura y<sub>c</sub> = L<sub>1</sub> = 4 m y a una distancia "
   "horizontal del eje del poste x<sub>c</sub> = L<sub>2</sub> + a/2 = 2,0 + 0,20 = <b>2,2 m</b>. "
   "Estos son los brazos de palanca que generan la flexion y la torsion.", small)
sp(6)

# Paso 2
P_("Paso 2 &mdash; Esfuerzos internos en la seccion critica (base, empotramiento)", H1)
P_("La fuerza F actua en z; trasladandola a la base A (centro de reacciones) mediante M = r &times; F, "
   "con r = (x<sub>c</sub>, y<sub>c</sub>, 0) = (2,2 ; 4,0 ; 0) m:", body)
P_("&bull; Fuerza axial (eje del poste, <i>y</i>):&nbsp; N = 0", eq)
P_("&bull; Esfuerzo de corte:&nbsp; V = F = %.0f N" % V, eq)
P_("&bull; Momento flector:&nbsp; M<sub>f</sub> = F &middot; y<sub>c</sub> = %.0f &middot; %.1f = <b>%.0f N&middot;m</b>" % (F, yc, Mf), eq)
P_("&bull; Momento torsor:&nbsp; T = F &middot; x<sub>c</sub> = %.0f &middot; %.1f = <b>%.0f N&middot;m</b>" % (F, xc, T), eq)
P_("La base es la seccion mas solicitada: la flexion crece con la altura (brazo y<sub>c</sub> maximo) "
   "y la torsion es constante a lo largo del poste (brazo x<sub>c</sub>). El corte transversal es pequeno "
   "y se verifica luego.", small)
sp(6)

# Paso 3
P_("Paso 3 &mdash; Propiedades geometricas de la seccion (tubo)", H1)
P_("R<sub>ext</sub> = D<sub>ext</sub>/2 = 0,06 m&nbsp;&nbsp;;&nbsp;&nbsp; R<sub>int</sub> = R<sub>ext</sub> &minus; e = 0,05 m", eq)
P_("I = (&pi;/4)(R<sub>ext</sub><sup>4</sup> &minus; R<sub>int</sub><sup>4</sup>) = %.3e m<sup>4</sup>" % I, eq)
P_("J = 2I = %.3e m<sup>4</sup>" % J, eq)
P_("W = I / R<sub>ext</sub> = %.3e m<sup>3</sup>&nbsp;&nbsp;;&nbsp;&nbsp; W<sub>p</sub> = J / R<sub>ext</sub> = %.3e m<sup>3</sup>" % (W, Wp), eq)
P_("A = &pi;(R<sub>ext</sub><sup>2</sup> &minus; R<sub>int</sub><sup>2</sup>) = %.3e m<sup>2</sup>" % Area, eq)
sp(6)

# Paso 4
P_("Paso 4 &mdash; Tensiones en la fibra mas solicitada", H1)
P_("Tension normal por flexion (fibra exterior):", body)
P_("&sigma; = M<sub>f</sub> / W = %.0f / %.3e = %.1f MPa" % (Mf, W, sigma/1e6), eq)
P_("Tension cortante por torsion (fibra exterior):", body)
P_("&tau; = T / W<sub>p</sub> = %.0f / %.3e = %.1f MPa" % (T, Wp, tau/1e6), eq)
P_("Cortante transversal (maximo en el eje neutro, donde &sigma; = 0):", body)
P_("&tau;<sub>V</sub> &asymp; 2V/A = %.2f MPa  (despreciable y en otro punto)" % (tau_v/1e6), eq)
sp(6)

# Paso 5
P_("Paso 5 &mdash; Tension combinada y factor de seguridad", H1)
P_("En la fibra exterior coexisten flexion (&sigma;) y torsion (&tau;). Estado plano de tension; "
   "se aplica un criterio de falla:", body)
P_("Von Mises:&nbsp; &sigma;<sub>eq</sub> = &radic;(&sigma;<sup>2</sup> + 3&tau;<sup>2</sup>) = "
   "&radic;(%.1f<sup>2</sup> + 3&middot;%.1f<sup>2</sup>) = <b>%.1f MPa</b>" % (sigma/1e6, tau/1e6, sig_vm/1e6), eq)
P_("Tresca:&nbsp; &sigma;<sub>eq</sub> = &radic;(&sigma;<sup>2</sup> + 4&tau;<sup>2</sup>) = <b>%.1f MPa</b>" % (sig_tr/1e6), eq)
P_("Factor de seguridad frente a la fluencia &sigma;<sub>0</sub> = 200 MPa:", body)
P_("FS (Von Mises) = &sigma;<sub>0</sub> / &sigma;<sub>eq</sub> = 200 / %.1f = <b>%.2f</b>&nbsp;&nbsp;&nbsp;&nbsp;"
   "FS (Tresca) = 200 / %.1f = <b>%.2f</b>" % (sig_vm/1e6, FS_vm, sig_tr/1e6, FS_tr), eq)
P_("Como FS &gt; 1 (&asymp; 2,3&ndash;2,4), <b>el tubo resiste con seguridad</b> la accion del viento.", body)
sp(6)

# Paso 6
P_("Paso 6 &mdash; Desplazamiento del extremo (cartel)", H1)
P_("Se usa el teorema de Castigliano considerando energia de flexion y de torsion "
   "(el aporte axial y de corte es despreciable). Con m = M/F (momento por unidad de carga):", body)
P_("Brazo (flexion): m = (2,2 &minus; x), x &isin; [0;2]&nbsp;&mdash;&nbsp;sin torsion.", small)
P_("Poste (flexion): m = (4 &minus; y); (torsion): m<sub>t</sub> = 2,2, y &isin; [0;4].", small)
P_("&delta;<sub>z</sub> = (F/EI)&int;m<sup>2</sup>ds + (F/GJ)&int;m<sub>t</sub><sup>2</sup>ds", eq)
P_("Integrales:&nbsp; brazo &int;(2,2&minus;x)<sup>2</sup>dx = %.3f&nbsp;;&nbsp; poste &int;(4&minus;y)<sup>2</sup>dy = %.3f&nbsp;;&nbsp; "
   "torsion &int;2,2<sup>2</sup>dy = %.2f  (m<sup>3</sup>)" % (int_arm_b, int_pole_b, int_pole_t), small)
P_("EI = %.3e N&middot;m<sup>2</sup>&nbsp;&nbsp;;&nbsp;&nbsp; GJ = %.3e N&middot;m<sup>2</sup>" % (EI, GJ), eq)
P_("&delta;<sub>flexion</sub> = %.1f mm&nbsp;&nbsp;+&nbsp;&nbsp;&delta;<sub>torsion</sub> = %.1f mm" % (delta_b*1000, delta_t*1000), eq)
P_("<b>&delta;<sub>z</sub> = %.1f mm &asymp; %.1f cm</b>" % (delta*1000, delta*100), eq)
P_("La torsion del poste (debida al brazo de 2,2 m) aporta cerca de la mitad del desplazamiento, "
   "ademas de la flexion del poste y del brazo.", small)
sp(8)

# Resumen
P_("Resumen de resultados", H1)
res = [
    ["Magnitud", "Simbolo", "Valor"],
    ["Fuerza equivalente del viento", "F", "%.0f N" % F],
    ["Momento flector en la base", "M<sub>f</sub>", "%.0f N&middot;m" % Mf],
    ["Momento torsor en el poste", "T", "%.0f N&middot;m" % T],
    ["Esfuerzo de corte", "V", "%.0f N" % V],
    ["Tension normal (flexion)", "&sigma;", "%.1f MPa" % (sigma/1e6)],
    ["Tension cortante (torsion)", "&tau;", "%.1f MPa" % (tau/1e6)],
    ["Tension equivalente (Von Mises)", "&sigma;<sub>eq</sub>", "%.1f MPa" % (sig_vm/1e6)],
    ["Factor de seguridad (Von Mises)", "FS", "%.2f" % FS_vm],
    ["Desplazamiento del extremo", "&delta;", "%.1f mm" % (delta*1000)],
]
rt = Table([[Paragraph(c, small) for c in row] for row in res],
           colWidths=[78*mm, 28*mm, 50*mm])
rt.setStyle(TableStyle([
    ('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#cccccc')),
    ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#1f4e79')),
    ('TEXTCOLOR',(0,0),(-1,0),colors.white),
    ('BACKGROUND',(0,1),(-1,-1),colors.HexColor('#fafbfd')),
    ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),
]))
# encabezado en blanco
res_hdr = [Paragraph("<font color='white'><b>%s</b></font>" % c, small) for c in res[0]]
rt._cellvalues[0] = res_hdr
story.append(rt)
sp(8)
P_("Nota: el resultado depende de la posicion supuesta del centroide de la placa "
   "(x<sub>c</sub> = L<sub>2</sub> + a/2, y<sub>c</sub> = L<sub>1</sub>). Si el brazo se conecta en el borde "
   "superior o inferior de la placa, basta cambiar y<sub>c</sub> por L<sub>1</sub> &plusmn; b/2 y rehacer "
   "los pasos 2 a 6 con el mismo procedimiento.", small)

doc = SimpleDocTemplate("/projects/sandbox/Solucion_Poste_BTS.pdf", pagesize=A4,
                        leftMargin=18*mm, rightMargin=18*mm,
                        topMargin=16*mm, bottomMargin=16*mm,
                        title="Solucion poste tubular - cartel BTS")
doc.build(story)
print("PDF generado correctamente.")
print("F=%.0f N  Mf=%.0f Nm  T=%.0f Nm" % (F, Mf, T))
print("sigma=%.1f MPa  tau=%.1f MPa  vm=%.1f MPa  FS=%.2f" % (sigma/1e6, tau/1e6, sig_vm/1e6, FS_vm))
print("delta=%.1f mm" % (delta*1000))
