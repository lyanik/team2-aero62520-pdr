"""Presentation drawings from the shared CAD scene, with VTK offscreen rendering.

Run from repo root: python scripts/fetch_visual_models.py; python scripts/render_cad.py
Requires cadquery, trimesh, pycollada, vtk, reportlab, pillow, numpy.
Nominal assembly views, not manufacturing drawings or clearance certification.
"""
from pathlib import Path
from functools import lru_cache
import io
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
import cad_scene as cs
from cable_routes import ROUTES

OUT=Path('coursework/CWK4_preliminary_design_review/2026_12_18_Team2_CWKDesign_CADRenderings_v03.pdf')
FIG=Path('docs/design/mechanical')
W,H=1800,1500
PAGE=(1190.55,841.89)
INK='#203747'; MUTED='#596977'; BLUE='#237fbd'; POWER='#b55f27'

@lru_cache(maxsize=1)
def scene_parts():
    return cs.parts()

class View:
    def __init__(self,eye,target,ortho=310,only=None,hide=(),routing=False,fit=True):
        self.eye=np.array(eye,float); self.target=np.array(target,float)
        self.fit=fit;self.ortho=ortho;self.only=only;self.hide=hide;self.routing=routing
        f=self.target-self.eye; f/=np.linalg.norm(f)
        up=np.array([0,0,1] if abs(f[2])<.99 else [0,1,0],float)
        self.right=np.cross(f,up);self.right/=np.linalg.norm(self.right)
        self.up=np.cross(self.right,f)
    def project(self,p):
        delta=np.asarray(p)-self.target
        return ((np.dot(delta,self.right)/(self.ortho*W/H)+1)*W/2,
                (1-np.dot(delta,self.up)/self.ortho)*H/2)
    def render(self):
        selected=[part for part in scene_parts() if (not self.only or part[3] in self.only) and part[3] not in self.hide]
        if self.fit:
            vertices=np.concatenate([m.vertices for _,m,_,_ in selected])
            u=vertices @ self.right;v=vertices @ self.up
            centre=(u.min()+u.max())/2*self.right+(v.min()+v.max())/2*self.up
            shift=centre-(self.target @ self.right)*self.right-(self.target @ self.up)*self.up
            self.eye+=shift;self.target+=shift
            self.ortho=max((v.max()-v.min())/2,(u.max()-u.min())/2*H/W)*1.10
        renderer=vtk.vtkRenderer();renderer.SetBackground(1,1,1)
        for name,mesh,color,group in scene_parts():
            if (self.only and group not in self.only) or group in self.hide: continue
            if self.routing and group=='cables' and name.endswith(' cable'):
                color=BLUE if name.startswith('D') else POWER
            points=vtk.vtkPoints();points.SetData(numpy_to_vtk(np.asarray(mesh.vertices),deep=True))
            poly=vtk.vtkPolyData();poly.SetPoints(points)
            faces=np.column_stack([np.full(len(mesh.faces),3),mesh.faces]).astype(np.int64)
            cells=vtk.vtkCellArray();cells.ImportLegacyFormat(numpy_to_vtkIdTypeArray(faces.ravel(),deep=True))
            poly.SetPolys(cells)
            normals=vtk.vtkPolyDataNormals();normals.SetInputData(poly);normals.SetFeatureAngle(48)
            normals.SplittingOn();normals.ConsistencyOn();normals.Update()
            mapper=vtk.vtkPolyDataMapper();mapper.SetInputConnection(normals.GetOutputPort());mapper.ScalarVisibilityOff()
            actor=vtk.vtkActor();actor.SetMapper(mapper)
            p=actor.GetProperty();p.SetColor(*[int(color[i:i+2],16)/255 for i in (1,3,5)])
            p.SetAmbient(.32);p.SetDiffuse(.68);p.SetSpecular(.16);p.SetSpecularPower(24)
            if name=='arm table':p.SetOpacity(.30)
            renderer.AddActor(actor)
        camera=renderer.GetActiveCamera();camera.SetPosition(*self.eye);camera.SetFocalPoint(*self.target)
        camera.SetViewUp(*self.up);camera.ParallelProjectionOn();camera.SetParallelScale(self.ortho)
        renderer.ResetCameraClippingRange()
        win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.SetSize(W,H);win.SetMultiSamples(4);win.AddRenderer(renderer)
        win.Render()
        capture=vtk.vtkWindowToImageFilter();capture.SetInput(win);capture.ReadFrontBufferOff();capture.SetInputBufferTypeToRGB();capture.Update()
        data=vtk_to_numpy(capture.GetOutput().GetPointData().GetScalars()).reshape(H,W,3)
        img=Image.fromarray(np.flipud(data).copy());win.Finalize()
        return img

def para(c,text,x,y,width,size=12,color=INK):
    style=ParagraphStyle('note',fontName='Helvetica',fontSize=size,leading=size*1.35,textColor=HexColor(color))
    p=Paragraph(text,style);_,h=p.wrap(width,1000);p.drawOn(c,x,y-h);return y-h

def page(c,number,title,subtitle,view,labels,notes):
    print('Rendering',title,flush=True)
    c.setFillColor(HexColor(INK));c.setFont('Helvetica-Bold',27);c.drawString(34,794,title)
    para(c,subtitle,34,774,1110,12,MUTED)
    image=view.render()
    # 780 x 650 maintains the renderer aspect ratio; large central subject + quiet sidebar.
    x,y,w,h=30,78,780,650
    c.drawImage(ImageReader(image),x,y,width=w,height=h)
    for i,(text,anchor) in enumerate(labels,1):
        u,v=view.project(anchor);px=x+u/W*w;py=y+(1-v/H)*h
        c.setFillColor(HexColor(INK));c.setStrokeColor(HexColor('#ffffff'));c.setLineWidth(1.3)
        c.circle(px,py,9,fill=1,stroke=1);c.setFillColor(HexColor('#ffffff'));c.setFont('Helvetica-Bold',9)
        c.drawCentredString(px,py-3,str(i))
    sy=720
    for i,(text,_) in enumerate(labels,1):
        c.setFillColor(HexColor(INK));c.setFont('Helvetica-Bold',12);c.drawString(835,sy-13,f'{i:02d}')
        sy=para(c,text,864,sy,282,12)-21
    sy-=8
    for heading,body in notes:
        c.setFillColor(HexColor(BLUE));c.setFont('Helvetica-Bold',11);c.drawString(835,sy,heading.upper())
        sy=para(c,body,835,sy-12,310,11,MUTED)-22
    if sy<90: raise ValueError(f'Page {number} sidebar overflows: {sy}')
    c.setStrokeColor(HexColor('#cbd4da'));c.setLineWidth(.6);c.line(34,63,1156,63)
    para(c,'Manufacturer arm and gripper meshes, custom parts from STL, other hardware simplified, nominal cable routes',34,51,950,9,MUTED)
    c.setFont('Helvetica',9);c.drawRightString(1156,38,f'Team 2, 08 Dec 2026, page {number}')
    c.showPage()
    return image

def figures():
    FIG.mkdir(parents=True,exist_ok=True)
    v=View((-120,-1500,145),(-120,0,145),ortho=345)
    im=v.render();d=ImageDraw.Draw(im)
    a=v.project((-425,0,50));b=v.project((170,0,50))
    for x in np.arange(a[0],b[0],24):d.line((x,a[1],min(x+14,b[0]),a[1]),fill=BLUE,width=3)
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',25) if Path('/System/Library/Fonts/Supplemental/Arial.ttf').exists() else ImageFont.load_default(size=25)
    for x in range(60,150,24):d.line((x,72,x+14,72),fill=BLUE,width=3)
    d.text((165,58),'Lidar scan plane 246 mm above floor',fill=BLUE,font=font)
    im.save(FIG/'pdr_side_v02.png',optimize=True)
    View((-820,550,510),(-150,0,120),ortho=340).render().save(FIG/'pdr_rear_v02.png',optimize=True)

def connection_map(c):
    c.setFillColor(HexColor(INK));c.setFont('Helvetica-Bold',27)
    c.drawString(34,794,'Cable connection map')
    para(c,'Logical connections. Use the routing views for physical placement; arrows identify the route, not the direction of Ethernet traffic.',34,774,1110,12,MUTED)
    def box(x,y,w,h,title,subtitle=''):
        c.setFillColor(HexColor('#f1f5f7'));c.setStrokeColor(HexColor('#a9bac5'));c.roundRect(x,y,w,h,6,fill=1,stroke=1)
        c.setFillColor(HexColor(INK));c.setFont('Helvetica-Bold',13);c.drawString(x+14,y+h-23,title)
        if subtitle:para(c,subtitle,x+14,y+h-33,w-28,10,MUTED)
    def route(points,label,lx,ly,col=BLUE):
        c.setStrokeColor(HexColor(col));c.setLineWidth(2)
        path=c.beginPath();path.moveTo(*points[0])
        for p in points[1:]:path.lineTo(*p)
        c.drawPath(path)
        for x,y in (points[0],points[-1]):
            c.setFillColor(HexColor(col));c.circle(x,y,3,fill=1,stroke=0)
        c.setFillColor(HexColor(col));c.setFont('Helvetica-Bold',11);c.drawString(lx,ly,label)
    c.setFillColor(HexColor(BLUE));c.setFont('Helvetica-Bold',15);c.drawString(40,718,'DATA  /  4 Ethernet + 2 USB links')
    box(45,560,170,75,'RealSense','USB-C camera socket')
    box(45,445,170,75,'Lidar + adapter','USB to the NUC')
    box(45,330,170,75,'Rover computer','Ethernet exit TBD')
    box(45,215,170,75,'Arm computer','Base Ethernet socket')
    box(390,560,170,75,'Jetson','USB camera + Ethernet')
    box(390,445,170,75,'NUC','USB lidar + Ethernet')
    box(760,325,340,270,'Network switch','Four occupied Ethernet ports; port numbering below is illustrative.')
    route([(215,598),(390,598)],'D1 (USB)',245,610)
    route([(215,483),(390,483)],'D3 (USB)',245,495)
    for y,t in [(535,'4  Jetson'),(490,'3  NUC'),(445,'2  Rover'),(400,'1  Arm')]:
        c.setFillColor(HexColor(INK));c.setFont('Helvetica',12);c.drawString(780,y-4,t)
    route([(215,250),(650,250),(650,400),(760,400)],'D2 (Ethernet)',405,260)
    route([(215,368),(610,368),(610,445),(760,445)],'D4 (Ethernet)',365,380)
    route([(560,480),(585,480),(585,490),(760,490)],'D5',680,502)
    route([(560,598),(705,598),(705,535),(760,535)],'D6',715,547)
    para(c,'USB links do not go through the Ethernet switch. All four computers connect to the switch with their own Ethernet cable.',45,164,1000,14)
    c.setFont('Helvetica',9);c.setFillColor(HexColor(MUTED));c.drawString(34,38,'Team 2  |  Nominal connectivity; physical socket positions require verification.');c.drawRightString(1156,38,'07')
    c.showPage()
    c.setFillColor(HexColor(INK));c.setFont('Helvetica-Bold',27);c.drawString(34,794,'Power routing concept')
    para(c,'Cable IDs match the physical routing view. Triggers, the 20 V split and voltage conversion are explicit junctions.',34,774,1110,12,MUTED)
    box(45,305,180,355,'One power bank','C1, C2 and USB-A outlets')
    box(415,585,160,70,'20 V PD trigger','C1 path')
    box(415,425,160,70,'20 V PD trigger','C2 path')
    box(650,425,130,70,'20 V split','2 × WAGO 221-413')
    box(900,585,220,70,'NUC','Supply to be verified')
    box(900,425,220,70,'Jetson','Supply to be verified')
    box(650,270,160,70,'DDR-60G-12','9–36 V in → 12 V 5 A out')
    box(900,270,220,70,'Arm','12 V supply input')
    box(900,120,220,70,'Network switch','5 V supply, model to be verified')
    route([(225,620),(415,620)],'P1',305,632,POWER)
    route([(575,620),(900,620)],'20 V',710,632,POWER)
    route([(225,460),(415,460)],'P2',305,472,POWER)
    route([(575,460),(650,460)],'',600,472,POWER)
    route([(780,460),(900,460)],'P2a',820,472,POWER)
    route([(715,425),(715,340)],'P2b',727,375,POWER)
    route([(810,305),(900,305)],'P4',835,317,POWER)
    route([(225,340),(300,340),(300,155),(900,155)],'P3 (USB-A, 5 V)',420,167,POWER)
    para(c,'Routing proposal only. Confirm bank output allocation, PD trigger behaviour, converter ratings, connector polarity and startup load before wiring.',45,96,1050,12,MUTED)
    c.setFont('Helvetica',9);c.setFillColor(HexColor(MUTED));c.drawString(34,38,'Team 2  |  Circuit approval is separate from this mechanical drawing update.');c.drawRightString(1156,38,'08')
    c.showPage()

def main():
    OUT.parent.mkdir(parents=True,exist_ok=True)
    c=canvas.Canvas(str(OUT),pagesize=PAGE,pageCompression=1)
    c.setTitle('Team 2 | Mechanical assembly and cable routing | revised 08 Dec 2026')
    im=page(c,1,'Assembly overview','Recognisable arm geometry, restrained colours and individual cable runs.',
      View((720,-850,530),(-120,0,140),ortho=350),[
      ('<b>myCobot 280 Pi + adaptive gripper.</b> Manufacturer visual meshes include the real curved links and articulated fingers.',(0,-10,290)),
      ('<b>Under-table camera bracket v05.</b> Below the acrylic on the arm’s two front M4 screws (slotted), web against the table edge.',(103,-25,78)),
      ('<b>One power bank in saddle v01.</b> Strap S1 through the saddle and round the table; 20 V split (WAGO) on the right strip.',(-86,-30,125)),
      ('<b>12 V converter (Mean Well DDR-60G-12).</b> Upright on a DIN rail in printed bracket v01, front-right corner; tab under pillar 2’s M6 screw.',(45,-82,180)),
      ('<b>Rear stack.</b> NUC in deck v06’s lips; switch and Jetson on the stack carrier, 2 mm above the NUC.',(-288,-55,104)),
      ('<b>Routed cables.</b> Light Ethernet, dark USB and power. Complete paths terminate at nominal connector sleeves.',(-120,-114,65))],
      [('Display pose','Arm pose is illustrative. Reach, moving clearance and actual hardware revision still need checking on the robot.'),
       ('Geometry','Bracket v05, rear deck v06, stack carrier v02, bank saddle v01 and converter bracket v01 from their STEP/STL; bought parts are envelopes.')])
    im.save(FIG/'assembly_overview_v02.png',optimize=True)
    page(c,2,'Rear layout and service access','The battery bay and detachable basket are shown separately from the fixed computer stack.',
      View((-820,550,510),(-150,0,120),ortho=340),[
      ('<b>Battery bay.</b> Yellow is the bay. Nothing fixed crosses its slide-back / lift-out path (checked in CAD); basket off first.',(-250,68,1)),
      ('<b>Basket tray.</b> Slides off its short rail after removing the retaining pin.',(-193,110,22)),
      ('<b>Rear deck v06.</b> One piece with NUC lips, four carrier towers, one strap groove over the supported plate, and a flange with a thumb screw.',(-330,15,6)),
      ('<b>Stack retention.</b> Carrier on the tower keys; strap S2 over the switch; ties K1/K2 at the front. Jetson on standoffs, fan open.',(-288,-38,104)),
      ('<b>Cable riser.</b> Bundle rises outside the front-right tower (tie T4); P1 and D3 continue to the NUC’s rear (T5).',(-243,-102,60))],
      [('Lidar visibility','The switch/Jetson stack rises above the scan plane and creates a rear blind sector. The side view makes this visible.'),
       ('Routing assumption','Rear-facing connectors are schematic. Confirm the actual port faces before cutting cables or finalising clips.')])
    page(c,3,'Side view and height relationships','Orthographic view from the robot’s right side. Heights below are nominal values from the design.',
      View((-120,-1500,145),(-120,0,145),ortho=345),[
      ('<b>Lidar scan:</b> 246 mm above floor (z = 50 mm in the CAD frame).',(-40,0,50)),
      ('<b>Acrylic top / arm mounting plane:</b> 279 mm above floor.',(65,0,83)),
      ('<b>Camera centre:</b> 274 mm above floor; nominal 15° downward tilt.',(103.1,0,78)),
      ('<b>Rear stack top:</b> ≈309 mm above floor (7 mm Jetson underside allowance); above the lidar plane.',(-300,-90,110)),
      ('<b>Power-bank top:</b> 321 mm above floor, on its saddle.',(-100,-80,125))],
      [('Frame','x forwards, y left, z up. z = 0 is the rover top plate, nominally 196 mm above the floor.'),
       ('Use','This view explains relative heights. Use the dimensioned part drawings for manufacture; do not scale measurements from a rendered picture.')])
    page(c,4,'Cable routing and endpoints','Top view with the arm hidden. Blue = data; copper = power. Routes are spread apart for readability.',
      View((-120,0,1200),(-120,0,0),ortho=245,hide={'arm'},routing=True),[
      ('<b>D1:</b> RealSense → Jetson USB.<br/><b>D2:</b> arm → switch.<br/><b>D3:</b> lidar adapter → NUC USB.',(70,-107,93)),
      ('<b>D4:</b> rover → switch.<br/><b>D5:</b> NUC → switch.<br/><b>D6:</b> Jetson → switch.<br/>Four Ethernet cables total.',(-300,-120,55)),
      ('<b>P1:</b> bank C1 / trigger → NUC.<br/><b>P2:</b> bank C2 / trigger → WAGO split, then Jetson (P2a) and converter (P2b).',(-98,-96,103)),
      ('<b>P3:</b> bank USB-A → switch.<br/><b>P4:</b> converter (front-right corner) → arm 12 V input.',(45,-82,140)),
      ('<b>Shared run:</b> D1+D2 in clips C1–C5; power over the table’s back edge; all join at the rear-right pillar (T1) → deck edge (T2) → riser (T4).',(-128,-92,66))],
      [('Before fitting','Check socket positions, cable diameters, plug access and bend radii. Spread-out display paths do not establish the required clip size.'),
       ('Source','Routes from scripts/cable_routes.py, the same polylines as cable-routing sheets CR-01 Rev C and the assembly checks.')])
    page(c,5,'Camera bracket and table routing','Arm hidden to expose the under-table attachment. Cable runs continue off the left edge towards the rear stack.',
      View((430,-470,385),(-35,-28,80),ortho=155,only={'table','cables'},routing=True,fit=False),[
      ('<b>Under-table bracket v05.</b> Held by the two front arm M4 screws through ±2 mm slots; low-head 1/4" bolt into the camera.',(50,22,69)),
      ('<b>Camera cradle.</b> Existing cradle and camera envelope, at the nominal tilt.',(110,15,78)),
      ('<b>D1 camera USB.</b> Side exit with a continuous curved path towards the table’s right edge.',(100,-67,80)),
      ('<b>Table-edge clips C1–C5.</b> Clip v03 as printed; C5 just in front of strap S1’s band. Power leads never go in the clips.',(-40,-109,72)),
      ('<b>Converter bracket v01.</b> DDR-60G-12 on a 52 mm DIN rail; 2 mm tab clamped under pillar 2’s M6 × 20. P2b in on the inboard side, P4 out to the arm.',(30,-82,150))],
      [('Bundle organisation','D1 and D2 share the clips; the power leads cross strap S1 on top and join them at the rear-right pillar. Service loop + SR1 at the camera.'),
       ('Assembly check','Confirm screw engagement, camera access and unplugging space on the fitted bracket. Routes must clear the gripper throughout motion.')])
    page(c,6,'Arm and adaptive gripper','Manufacturer geometry replaces the previous cylinders, spheres and single gripper capsule.',
      View((650,-800,560),(25,-10,270),ortho=200,only={'arm'}),[
      ('<b>Base housing.</b> Mesh envelope checked at approximately 98.47 × 92.64 × 80.90 mm; factory mounting plate omitted.',(0,0,124)),
      ('<b>Six-joint arm.</b> URDF joint and visual transforms preserve the manufacturer’s link geometry.',(20,-20,310)),
      ('<b>Adaptive gripper.</b> Both fingers and parallel linkages are present; mimic joints set a visible opening.',(108,-105,455))],
      [('Source','Elephant Robotics mycobot_ros2, mycobot_280_pi_adaptive_gripper.urdf; pinned commit 03e6f94e522c.'),
       ('Limits','Visual model only. Verify that the physical gripper is this adaptive variant. The displayed joint angles are not a certified carry pose.')])
    connection_map(c)
    c.save();figures();print('Wrote',OUT,flush=True)

if __name__=='__main__':main()
