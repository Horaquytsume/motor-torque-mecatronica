#!/usr/bin/env python3
# Simulador educativo: modelos aproximados, não representam verículos reais.
import math
import sys

MOTORES = {
    'Hidrogênio': dict(torque=220, potencia=125, lenta=800, maximo=6000, eficiencia=.32, energia=33.33, unidade='kg', lenta_uso=.08),
    'Gasolina': dict(torque=230, potencia=130, lenta=800, maximo=6000, eficiencia=.30, energia=8.8, unidade='L', lenta_uso=.65),
    'Etanol': dict(torque=240, potencia=135, lenta=850, maximo=6000, eficiencia=.30, energia=5.9, unidade='L', lenta_uso=.95),
    'Diesel': dict(torque=360, potencia=125, lenta=750, maximo=4500, eficiencia=.38, energia=9.8, unidade='L', lenta_uso=.48),
    'Elétrico': dict(torque=300, potencia=150, lenta=0, maximo=12000, eficiencia=.88, energia=1, unidade='kWh', lenta_uso=0),
}
MARCHAS = (3.4, 2.1, 1.4, 1.0, .78)
FASES = ('Admissão', 'Compressão', 'Expansão', 'Escape')
EXPLICACOES = ('A mistura entra e o pistão desce.', 'A mistura é comprimida com as válvulas fechadas.', 'A combustão empurra o pistão para baixo.', 'Os gases saem enquanto o pistão sobe.')
DESLOCAMENTOS = (0, 180, 540, 360)

class Simulacao:
    def __init__(self):
        self.tipo = 'Hidrogênio'
        self.rpm_visual = 2000
        self.carga = 50
        self.ritmo = 1
        self.angulo = 0.0
        self.animando = True
        self.fundido = False
        self.cilindro = 0
        self.resetar_percurso()

    def resetar_percurso(self):
        self.velocidade = self.distancia = self.consumo = 0.0
        self.rpm = self.torque = self.forca = self.potencia = self.fluxo = 0.0
        self.acelerador = self.freio = self.freio_aplicado = 0.0
        self.marcha = 0
        self.dirigindo = False
        self.marcas = []
        self.marca_ativa = None

    def trocar_motor(self, tipo):
        if tipo not in MOTORES:
            raise ValueError('Motor desconhecido')
        self.tipo = tipo
        self.resetar_percurso()

    def falhar(self):
        if self.tipo != 'Hidrogênio':
            return False
        self.fundido = True
        self.animando = False
        self.dirigindo = False
        return True

    def reparar(self):
        self.fundido = False

    def passo(self, dt):
        dt = max(0., min(float(dt), .05))
        if self.animando and not self.fundido:
            self.angulo = (self.angulo + dt * 90 * self.ritmo * self.rpm_visual / 2000) % 720
        if not self.dirigindo or (self.fundido and self.tipo == 'Hidrogênio'):
            return
        p = MOTORES[self.tipo]
        eletrico = self.tipo == 'Elétrico'
        raio, massa = .31, 1500
        rpm_roda = self.velocidade / raio * 60 / (2 * math.pi)
        relacao = 9 if eletrico else MARCHAS[self.marcha] * 3.8
        acoplado = rpm_roda * relacao
        if eletrico:
            self.rpm = min(p['maximo'], acoplado)
        else:
            if acoplado > p['maximo'] * .84 and self.marcha < 4:
                self.marcha += 1
            elif acoplado < p['maximo'] * .28 and self.marcha > 0:
                self.marcha -= 1
            relacao = MARCHAS[self.marcha] * 3.8
            acoplado = rpm_roda * relacao
            alvo = max(p['lenta'], min(p['maximo'], max(acoplado, p['lenta'] + self.acelerador * 7 * (1 if self.velocidade < 2 else 0))))
            self.rpm += (alvo - self.rpm) * min(1, dt * 3)
        self.freio_aplicado += (self.freio / 100 - self.freio_aplicado) * (1 - math.exp(-dt * 7))
        acelerador = self.acelerador / 100 * (1 - min(1, self.freio_aplicado * 5))
        curva = 1 if eletrico else max(.42, 1 - .48 * ((self.rpm - p['maximo'] * .52) / (p['maximo'] * .52)) ** 2)
        torque_max = min(p['torque'] * curva, p['potencia'] * 1000 / max(self.rpm * 2 * math.pi / 60, 1))
        self.torque = acelerador * torque_max
        self.potencia = self.torque * self.rpm * 2 * math.pi / 60 / 1000
        self.forca = self.torque * relacao * (92 if eletrico else .88) / raio
        resistencia = (massa * 9.81 * .012 if self.velocidade > .01 else 0) + .5 * 1.225 * .67 * self.velocidade ** 2
        anterior = self.velocidade
        self.velocidade = max(0, self.velocidade + (self.forca - resistencia - self.freio_aplicado * 7000) / massa * dt)
        limite = p['maximo'] * 2 * math.pi / 60 * raio / (9 if eletrico else MARCHAS[4] * 3.8)
        self.velocidade = min(self.velocidade, limite)
        self.distancia += (anterior + self.velocidade) * .5 * dt / 1000
        self.fluxo = self.potencia / p['eficiencia'] + .4 if eletrico else p['lenta_uso'] + self.potencia / (p['eficiencia'] * p['energia'])
        self.consumo += self.fluxo * dt / 3600
        if self.freio > 0 and self.velocidade > .15:
            if self.marca_ativa is None:
                self.marca_ativa = [self.distancia, self.distancia]
                self.marcas.append(self.marca_ativa)
                self.marcas = self.marcas[-100:]
            self.marca_ativa[1] = self.distancia
        else:
            self.marca_ativa = None
        if self.tipo == 'Hidrogênio':
            self.rpm_visual = max(600, min(6000, self.rpm))

    def fase(self, cilindro=None):
        i = self.cilindro if cilindro is None else cilindro
        angulo = (self.angulo + DESLOCAMENTOS[i]) % 720
        return int(angulo // 180), (1 - math.cos(math.radians(angulo % 360))) / 2

def autoteste():
    s = Simulacao(); s.diregindo = True; s.acelerador = 100
    for _ in range(400): s.passo(.05)
    assert s.velocidade > 0 and s.distancia > 0 and s.consumo > 0 and s.forca > 0
    antes = s.velocidade; s.acelerador = 0; s.freio = 100
    for _ in range(100): s.passo(.05)
    assert s.velocidade < antes and len(s.marcas) > 0
    assert s.falhar() and not s.dirigindo and not s.animando
    s.reparar(); assert not s.fundido
    for nome in MOTORES:
        s.trocar_motor(nome); s.dirigindo = True; s.acelerador = 50
        for _ in range(100): s.passo(.05)
        assert s.velocidade > 0 and s.consumo > 0 and math.isfinite(s.rpm)
    print('Autoteste aprovado: motores, aceleração, frenagem, consumo, falha e reparo.')

if '--teste' in sys.argv:
    autoteste()
    sys.exit(0)

try:
    from kivy.app import App
    from kivy.clock import Clock
    from kivy.core.window import Window
    from kivy.graphics import Color, Rectangle, Ellipse, Line, Quad
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.button import Button
    from kivy.uix.label import Label
    from kivy.uix.scrollview import ScrollView
    from kivy.uix.slider import Slider
    from kivy.uix.spinner import Spinner
    from kivy.uix.widget import Widget
except ImportError:
    print('Instale a biblioteca Kivy para executar o simulador: python -m pip install kivy')
    sys.exit(1)

Window.clearcolor = (1, 1, 1, 1)

class Cena(Widget):
    def __init__(self, sim, **kwargs):
        super().__init__(**kwargs)
        self.sim = sim
        self.giro = .55
        self.elevacao = .35
        self.zoom = 1.0
        self.bind(pos=self.desenhar, size=self.desenhar)

    def desenhar(self, *args):
        s = self.sim
        x, y = self.pos; w, h = self.size
        with self.canvas:
            self.canvas.clear()
            Color(.96, .98, .98); Rectangle(pos=(x, y), size=(w, h))
            Color(.82,.86,.85); Rectangle(pos=(x+4, y+h*.18), size=(w-8, 3))
            for ini, fim in s.marcas:
                px1 = x+w*.34 - (s.distancia-ini)*2500
                px2 = x+w*.34 - (s.distancia-fim)*2500
                if px2 > x and px1 < x+w*.53:
                    Color(.07,.07,.07); Line(points=[max(x,px1),y+h*.18+3,min(x+w*.53,px2),y+h*.18+3], width=2)
            # Carro preto com luz traseira e nome na porta; desenho esquemático.
            bx=x+w*.05; by=y+h*.18+8; bw=w*.48; bh=h*.14
            Color(.06,.07,.08); Rectangle(pos=(bx,by+bh*.35),size=(bw,bh*.65))
            Quad(points=[bx+bw*.18,by+bh,bx+bw*.30,by+bh*1.55,bx+bw*.65,by+bh*1.55,bx+bw*.78,by+bh])
            Color(.62,.75,.78); Quad(points=[bx+bw*.31,by+bh*1.03,bx+bw*.35,by+bh*1.44,bx+bw*.49,by+bh*1.44,bx+bw*.49,by+bh*1.03])
            Quad(points=[bx+bw*.52,by+bh*1.03,bx+bw*.52,by+bh*1.44,bx+bw*.63,by+bh*1.44,bx+bw*.72,by+bh*1.03])
            Color(.1,.1,.1)
            for wx in (bx+bw*.2,bx+bw*.77):
                Ellipse(pos=(wx-bh*.28,by-bh*.13),size=(bh*.56,bh*.56))
                Color(.7,.72,.72); Ellipse(pos=(wx-bh*.11,by+ba*.04),size=(bh*.22,ba*.22)); Color(.1,.1,.1)
            Color(1,.03,.03) if s.freio > 0 else Color(.42,.12,.12)
            Rectangle(pos=(bx,by+bh*.65),size=(max(4,bw*.025),ba*.25))
            # Projeção tridimensional simples em perspectiva, não um modelo mecânico real.
            cx=x+w*.64; cy=y+h*.54; escala=min(w*.063,h*.09)*self.zoom
            def proj(px,py,pz):
                a=self.giro; ca=math.cos(a); sa=math.sin(a)
                xx=px*ca-py*sa; profund=px*sa+py*ca
                return (cx+xx*escala, cy+(pz-profund*self.elevacao)*escala)
            def linha3(a,b,cor=(.3,.4,.43),largura=1):
                Color(*cor); Line(points=[*proj(*a),*proj(*b)], width=largura)
            for i in range(4):
                px=(i-1.5)*1.15; fase,desce=s.fase(i)
                bottom=-1.0; top=1.45; r=.43
                # Faces e arestas da camaça desenhadas em projeção 3D.
                vertices=[proj(px-r,-r,bottom),proj(px+r,-r,bottom),proj(px+r,-r,top),proj(px-r,-r,top)]
                Color(.66,.72,.73,.8); Quad(points=[v for q in vertices for v in q])
                for yy in (-r,r):
                    for xx in (px-r, px+r): linha3((xx,yy,bottom),(xx,yy,top),(.25,.33,.35),1)
                    linha3((px-r,yy,top),(px+r,yy,top))
                    linha3((px-r,yy,bottom),(px+r,yy,bottom))
                for z in (bottom,top):
                    for xx in (px-r, px+r): linha3((xx,-r,z),(xx,r,z))
                pz=1.0-desce*1.45
                cor=(1,.35 + .003*s.carga,.12) if fase==2 and not s.fundido else (.18,.38 + .002*s.carga,.42)
                linha3((px-r,-r-.02,pz),(px+r,-r-.02,pz),cor,3)
                linha3((px,-r-.04,pz),( px,-r-.04,bottom),(.2,.25,.27),2)
            linha3((-2.1,0,-1.15),(2.1,0,-1.15),(.1,.15,.16),3)
        self.car_label.text = 'yann'
        self.car_label.pos=(bx+bw*.39,by+ba*.36)
        self.car_label.size=(bw*.21,bh*.43)

    def on_parent(self,&�args):
        if self.parent and not hasattr(self,'car_label'):
            self.car_label=Label(text='yann',color=(1,1,1,1),font_size='12sp',size_hint=(None,None))
            self.add_widget(self.car_label)
            self.desenhar()

class Simulador(App):
    def build(self):
        self.title='Simulador de motores — Yann'
        self.s=Simulacao()
        scroll=ScrollView(do_scroll_x=False)
        self.root_box=BoxLayout(orientation='vertical',size_hint_y=None,padding=12,spacing=9)
        self.root_box.bind(minimum_height=self.root_box.setter('height'))
        scroll.add_widget(self.root_box)
        self.texto('Simulador de motores — Yann', 45, 23, bold=True)
        self.texto('Modelo educativo aproximado € fundo branco • controles para toque', 42, 14)
        self.cena=Cena(self.s,size_hint_y=None,height=270); self.root_box.add_widget(self.cena)
        self.rotulo_fase=self.texto('',65,15)
        self.botoes(['Girar ↶','Girar ↷','Vista superior','Restaurar visão'], [lambda *_:self.girar(-.3),lambda *_:self.girar(.3),self.superior,self.restaurar])
        self.botoes(['Aproximar','Afastar'], [lambda *_:self.zoom(1.15),lambda *_:self.zoom(1/1.15)])
        self.texto('Explorar o motor a hidrogênio',38,19,bold=True)
        self.botoes(['Cil. 1','Cil. 2','Cil. 3','Cil. 4'],[lambda _,i=i:self.selecionar(i) for i in range(4)])
        self.botoes(['−90°','+90°','Pausar / continuar','Reiniciar ciclo'],[lambda *_:self.mover(-90),lambda *_:self.mover(90),self.ciclo,self.reiniciar_ciclo])
        self.barra('Rotação visual (rpm)',600,6000,2000,lambda v:setattr(self.s,'rpm_visual',v))
        self.barra('Carga (%)',0,100,50,lambda v:setattr(self.s,'carga',v))
        self.barra('Velocidade da animação',.25,3,1,lambda v:setattr(self.s,'ritmo',v))
        self.botoes(['Simular motor fundido','Reparar motor'],[self.falhar,self.reparar])
        self.status=self.texto('Motor disponível.',55,14)
        self.texto('Direção e comparação',38,19,bold=True)
        escolha=Spinner(text='Hidrogênio',values=tuple(MOTORES),size_hint_y=None,height=48,background_normal='',background_color=(.10,.43,.38,1))
        escolha.bind(text=self.trocar); self.root_box.add_widget(escolha)
        self.pedal=self.barra('Acelerador (%)',0,100,0,lambda v:setattr(self.s,'acelerador',v))
        self.freio=self.barra('Freio (%)',0,100,0,lambda v:setattr(self.s,'freio',v))
        self.botoes(['Iniciar / pausar percurso','Zerar percurso'],[self.percurso,self.reset])
        linha=BoxLayout(size_hint_y=None,height=48,spacing=6)
        for nome, atributo, barra in [('Segure para acelerar','acelerador',self.pedal),('Segure para frear','freio',self.freio)]:
            btn=Button(text=nome,background_normal='',background_color=(.13,.42,.38,1),font_size='14sp')
            def press(inst, a=atributo, b=barra):
                inst.valor_anterior=b.value; b.value=100
            def release(inst, a=atributo, b=barra): b.value=getattr(inst,'valor_anterior',0)
            btn.bind(on_press=press,on_release=release); linha.add_widget(btn)
        self.root_box.add_widget(linha)
        self.metricas=self.texto('',190,16)
        self.texto('Comparação de vaículos hipotéticos',40,19,bold=True)
        texto='\n'.join(f"{n}: {p['torque']} N·m / {p['potencia']} kw · {p['unidade']}" for n,p in MOTORES.items())
        self.texto(texto,150,15)
        self.texto('O desenho do motor representa apenas o motor a combustão de hidrogênio. O motor elétrico usa bateria, não combustível. Valores, consumo, marchas e força são estimativas didáticas, não dados de um modelo real.',105,14)
        Clock.schedule_interval(self.atualizar,1/30)
        return scroll

    def texto(self, texto, altura, tamanho, bold=False):
        label=Label(text=texto,color=(.10,.18,.20,1),font_size=str(tamanho)+'sp',bold=bold,size_hint_y=None,height=altura,halign='left',valign='middle')
        label.bind(size=lambda inst, value:setattr(inst,'text_size',(max(1,inst.width-6),None)))
        self.root_box.add_widget(label); return label
    def botoes(self, nomes, funcoes):
        linha=BoxLayout(size_hint_y=None,height=48,spacing=5)
        for nome, func in zip(nomes,funcoes):
            b=Button(text=nome,font_size='13sp',background_normal='',background_color=(.10,.43,.38,1))
            b.bind(on_release=func); linha.add_widget(b)
        self.root_box.add_widget(linha)
    def barra(self, nome, minimo, maximo, valor, callback):
        rotulo=self.texto('',27,14)
        slider=Slider(min=minimo,max=maximo,value=valor,size_hint_y=None,height=40)
        def alterou(inst, v):
            rotulo.text=f'{nome}: {v:.1f}' if maximo == 3 else f'{nome}: {v:.0f}'
            callback(v)
        slider.bind(value=alterou); alterou(slider,valor)
        self.root_box.add_widget(slider); return slider
    def girar(self, valor): self.cena.giro+=valor
    def superior(self,*_): self.cena.elevacao=1.0
    def restaurar(self,*_): self.cena.giro=.55; self.cena.elevacao=.35; self.cena.zoom=1
    def zoom(self,v): self.cena.zoom=max(.5,min(1.5,self.cena.zoom*v))
    def selecionar(self,i): self.s.cilindro=i
    def mover(self,valor):
        if not self.s.fundido: self.s.animando=False; self.s.angulo=(self.s.angulo+valor)%720
    def ciclo(self,*_):
        if not self.s.fundido: self.s.animando=not self.s.animando
    def reiniciar_ciclo(self,*_):
        if not self.s.fundido: self.s.angulo=0
    def falhar(self,*_):
        self.status.text='Motor fundido e travado. Repare para retomar.' if self.s.falhar() else 'Selecione hidrogênio para simular a falha do motor 3D.'
    def reparar(self,*_): self.s.reparar(); self.status.text='Motor reparado. Retome o ciclo e o percurso quando desejar.'
    def trocar(self,inst,nome):
        self.s.trocar_motor(nome); self.pedal.value=0; self.freio.value=0
    def percurso(self,*_):
        if self.s.fundido and self.s.tipo=='Hidrogênio': self.status.text='Repare o motor antes de iniciar o percurso.'
        else: self.s.dirigindo=not self.s.dirigindo
    def reset(self,*_): self.s.resetar_percurso(); self.pedal.value=0; self.freio.value=0
    def atualizar(self,dt):
        s=self.s; s.passo(dt); self.cena.desenhar()
        fase,_=s.fase(); estado='travado' if s.fundido else ('em movimento' if s.animando else 'pausado')
        self.rotulo_fase.text=f'Cilindro {s.cilindro+1} · {FASES[fase]} · {s.angulo:.0f}° · {estado}\n{EXPLICACOES[fase]}'
        p=MOTORES[s.tipo]; marcha='Redução fixa' if s.tipo=='Elétrico' else (f'{s.marcha+1}* ' if s.dirigindo else '—')
        media=f'{s.consumo/s.distancia*100:.2f} {p["unidade"]}/100 km' if s.distancia>=.05 else 'disponível após 50 m'
        self.metricas.text=(f'{s.tipo} · {"Percurso ativo" if s.dirigindo else "Percurso pausado"}\n'
            f'Velocidade: {s.velocidade*3.6:.0f} km/h   |   Rotação: {s.rpm:.0f} rpm\n'
            f'Marcha: {marcha}   |   Torque: {s.torque:.0f} N·m\n'\n            f'Força nas rodas: {s.forca:.0f} N   |   Potência: {s.potencia:.1f} kW\n'
            f'Uso instantâneo: {s.fluxo if s.dirigindo else 0:.2f} {p["unidade"]}/h\n'\n            f'Total: {s.consumo:.3f} {p["unidade"]}   |   Distância: {s.distancia:.2f} km\n'
            f'Média: {media}')

if __name__ == '__main__':
    Simulador().run()
