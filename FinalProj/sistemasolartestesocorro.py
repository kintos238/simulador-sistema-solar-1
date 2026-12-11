import pygame
import math
import tkinter

root = tkinter.Tk()
root.withdraw()
winx, winy = root.winfo_screenwidth(), root.winfo_screenheight()

pygame.init()

# =-=-=-=-= CONSTANTES =-=-=-=-=
IDEALX, IDEALY = 1920, 1080

WIDTH, HEIGHT = winx, winy#winx*7/8, winy*7/8
print("w: " + str(WIDTH))
print("h: " + str(HEIGHT))

PROPORCAO = WIDTH/IDEALX
G = 70*PROPORCAO
SUN_MASS = 100000
LIGHTSPEED = 3000

sol = None
mercurio = None
venus = None
terra = None
marte = None
jupiter = None
saturno = None
urano = None
netuno = None
lua = None
# =-=-=-=-= CORES =-=-=-=-=
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (150, 150, 150)

GREEN = (40, 237, 80)
BLUE = (23, 103, 252)
RED = (252, 23, 34)
YELLOW = (255, 224, 48)
ORANGE = (255, 135, 43 )
PINK = (240, 41, 223)
CYAN = (58, 240, 225)
PURPLE = (104, 74, 255)

colors_list = [YELLOW, ORANGE, BLUE, RED, PINK, CYAN, GRAY, PURPLE, GREEN]
# =-=-=-=-= VARIAVEIS E LISTAS E AFINS =-=-=-=-=
GAMESTATE = "MENU"

IMAGENS = []
BUTTONS = []
sliders = []
mouse = 0
cx, cy = WIDTH/2, HEIGHT/2
PAUSE = True
FONT = pygame.font.SysFont(None, 36)
MOON = False

# =-=-=-=-= PYGAME STUFF =-=-=-=-=
tela = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Simulação do Sistema Solar")
clock = pygame.time.Clock()
frames = 120
deltaTime = 1/frames
TIME_SCALE = 1
conv = 6.717*frames
f = 0

# =-=-=-=-= CLASSES =-=-=-=-=
class Texto:
    def __init__(self, font, text, color, pos):
        self.font = font
        self.text = text
        self.color = color
        self.x = pos[0]*PROPORCAO
        self.y = pos[1]*PROPORCAO

        self.surf = font.render(text, True, color)
        self.rect = self.surf.get_rect()
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    def render(self):
        #self.rect.x = int(x)
        #self.rect.y = int(y)
        self.surf = self.font.render(self.text, True, self.color)
        tela.blit(self.surf, self.rect)


class Imagem:
    def __init__(self, name, scale, pos, auto):
        self.name = name
        self.scale = scale*PROPORCAO
        self.x = pos[0]*PROPORCAO
        self.y = pos[1]*PROPORCAO
        self.img = None
        self.rect = None
        self.image = None
        if auto:
            IMAGENS.append(self)
        self.loadFiles()

    def loadFiles(self):
        self.image = pygame.image.load("images\\" + self.name + ".png")
        self.img = pygame.transform.scale(self.image, (self.scale, self.scale))
        self.rect = self.img.get_rect()

    def loadAll(self, scale=None, where=None):
        if scale is None:
            scale = self.scale
        self.img = pygame.transform.scale(self.image, (scale, scale))
        self.rect.x = self.x
        self.rect.y = self.y
        if where is None:
            tela.blit(self.img, self.rect)
        else:
            tela.blit(self.img, where.rect)


class Button:
    def __init__(self, name, scale, pos, toggle, do, auto=True, alwaysrender=False):
        self.TG = toggle
        self.pressed = False
        self.toggle = False
        self.scale = scale
        self.name = name
        self.auto = auto
        self.render = alwaysrender
        self.x = pos[0]
        print(self.name + ": " + str(self.x))
        self.y = pos[1]
        self.do = do
        self.collide = False

        self.img = Imagem(self.name, self.scale, [self.x, self.y], False)
        self.pressedimg = Imagem(self.name + "Done", self.scale, [self.x, self.y], False)

        self.currentimg = self.img
        self.rect = self.img.rect

        BUTTONS.append(self)

    def press(self):
        if self.TG:
            self.toggle = not self.toggle
            self.do(self.toggle)
            if self.toggle:
                self.currentimg = self.pressedimg
            else:
                self.currentimg = self.img

        else:
            self.currentimg = self.pressedimg
            self.pressed = True
            self.do()

    def unpress(self):
        if not self.TG:
            self.pressed = False
            self.currentimg = self.img

    def checkPress(self, mx, my):
        if self.rect.collidepoint(mx, my):
            self.collide = True
        else:
            self.collide = False

        '''
            if self.TG:
               # pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                if c:
                    self.pressed = True
                    self.toggle = not self.toggle
            else:
                self.pressed = False

            if self.toggle:
                self.currentimg = self.pressedimg
            else:
                if self.currentimg != self.img:
                    self.currentimg = self.img
        else:
            if c:
                self.pressed = True
                
        if self.toggle:
            self.currentimg = self.pressedimg
        else:
            if self.currentimg != self.img:
                self.currentimg = self.img
        '''


class Slider:
    def __init__(self, size, maximo, pos, value, title, auto=False):
        self.width = size[0]*PROPORCAO
        self.height = size[1]*PROPORCAO
        self.max = maximo
        self.x = pos[0]*PROPORCAO
        self.y = pos[1]*PROPORCAO
        self.ballX = 0
        self.value = value
        self.actualValue = self.value*self.max
        self.auto = auto

        self.text = Texto(FONT, title, WHITE, [self.x, self.y - self.height*2])
        self.rect = pygame.draw.rect(tela, GRAY, [self.x, self.y, self.width, self.height])
        self.ball = pygame.draw.circle(tela, WHITE, [self.x + self.ballX, self.y], self.height)
        self.fill = pygame.draw.rect(tela, WHITE, [self.x, self.y, self.value * self.width, self.height])

        if not self.auto:
            sliders.append(self)

    def draw(self):
        self.ballX = self.value * self.width
        self.rect = pygame.draw.rect(tela, GRAY, [self.x, self.y, self.width, self.height])
        self.ball = pygame.draw.circle(tela, WHITE, [self.x + self.ballX, self.y + self.height/2], self.height)
        self.fill = pygame.draw.rect(tela, WHITE, [self.x, self.y, self.value * self.width + self.height/2, self.height])
        self.text.render()

    def updateBall(self, mouse_x):
        if mouse_x >= self.x + self.width:
            self.value = 1
        elif mouse_x <= self.x:
            self.value = 0
        else:
            self.value = (mouse_x - self.x) / self.width

        self.ballX = self.value * self.width
        #print(self.value)

    def getValue(self):
        return self.value*self.max


class Corpo:
    def __init__(self, name, massa, distance, scale, mainOrbit=None):
        self.img = None
        self.rect = None
        self.showOrbit = False
        self.canExplode = True
        self.Omassa = massa
        self.massa = self.Omassa
        self.distance = distance*PROPORCAO
        self.SM = 1000
        self.name = name
        self.Oname = name
        self.Oscale = scale * PROPORCAO
        self.x = cx
        self.y = cy
        self.scale = self.Oscale
        self.y = cy
        self.vx = 0
        self.vy = 0
        self.BLACKHOLE = False

        self.sMass = self.scale/2*LIGHTSPEED**2/(2*G)
        #print(self.name + ": " + str(self.sMass))
        #print(self.name + ": " + str(self.period))
        self.collide = False
        self.EXIST = True
        corposHandler["objects"].append(self)
        corposHandler["names"].append(self.name)
        self.renderStuff(self.scale)
        self.ax = 0.0
        self.ay = 0.0
        self.f = 0.0
        self.k = 30*PROPORCAO
        self.c = 0.0025*PROPORCAO
        self.arrows = False
        self.slider = Slider([400, 20], self.Omassa*self.SM, [10, 45], 0.5, self.name, True)
        self.button = Button("explode", 50, [10, 80], True, self.unexist, False)
        self.path = []


        if mainOrbit is not None:
            self.mainOrbit = mainOrbit
        else:
            self.mainOrbit = self

        self.x = self.mainOrbit.x + distance * PROPORCAO

        if abs(self.mainOrbit.x-self.x) != 0:
            self.vy = self.mainOrbit.vy + math.sqrt(G*self.mainOrbit.massa/abs(self.mainOrbit.x-self.x))
        else:
            self.vy = self.mainOrbit.vy

        self.period = 2 * math.pi * math.sqrt(self.distance ** 3 / (self.mainOrbit.massa * G))
        self.maxlength = self.period * frames

        if self.name == "terra":
            global conv
            conv = round(self.period, 4)*frames

        #self.slider = Slider(0, 0, 0)

    def initialize(self):
        self.EXIST = True
        self.massa = self.Omassa
        self.slider.value = 0.5
        self.x = self.mainOrbit.x + self.distance*PROPORCAO
        self.y = cy
        self.name = self.Oname
        self.vx = 0
        self.vy = 0
        self.scale = self.Oscale
        if abs(self.mainOrbit.x-self.x) != 0:
            self.vy = self.mainOrbit.vy + math.sqrt(G*self.mainOrbit.massa/abs(self.mainOrbit.x-self.x))#speed[1]
        else:
            self.vy = 0
        self.ax = 0.0
        self.ay = 0.0
        self.f = 0.0
        self.k = 30*PROPORCAO
        self.c = 0.0025*PROPORCAO
        self.path = []
        self.BLACKHOLE = False

        self.renderStuff(self.scale)

    def dist(self, outro):
        dx = outro.x - self.x
        dy = outro.y - self.y

        ds = math.sqrt(dx ** 2 + dy ** 2)
        return dx, dy, ds

    def gravidade(self, outro):
        dx, dy, ds = self.dist(outro)

        if not self.BLACKHOLE and self.massa >= self.sMass:
            self.BLACKHOLE = True
            self.name = "blackhole"
            self.scale /= 2
            self.massa *= 100
            self.renderStuff(self.scale)

        if ds != 0:
            self.f = G * outro.massa / ds ** 2
            if self.name == "sol" and MOON:
                self.ax += self.f * dx / (ds*100)
                self.ay += self.f * dy / (ds*100)
            else:
                self.ax += self.f * dx / ds
                self.ay += self.f * dy / ds
        else:
            self.f = 0
            self.ax += 0
            self.ay += 0
        if self.name != "sol":
            self.drawArrow(outro)
            self.drawSpeed()


    def move(self):
        self.vx += self.ax*deltaTime * TIME_SCALE
        self.vy += self.ay*deltaTime * TIME_SCALE

        self.x += self.vx*deltaTime * TIME_SCALE
        self.y += self.vy*deltaTime * TIME_SCALE
        self.massa = self.Omassa * 10**(self.slider.value*6 - 3)

        self.path.append((int(self.x), int(self.y)))
        if len(self.path) > self.maxlength:
            self.path.pop(0)

    def renderStuff(self, s):
        image = pygame.image.load("images\\" + self.name + ".png")
        if not self.BLACKHOLE:
            self.img = pygame.transform.scale(image, (s, s))
        else:
            self.img = pygame.transform.scale(image, (s*1.68, s))
        self.rect = self.img.get_rect()

    def collisionCheck(self, outro):
        if outro != self:
            ds = self.dist(outro)[2]
            if ds <= self.scale/2 + outro.scale/2:
                return True
            else:
                return False
        else:
            return False

    def drawArrow(self, outro):
        COLOR = colors_list[corposHandler["objects"].index(outro)]
        k = self.k
        if outro.name == "sol":
            k /= 10000

        if MOON:
            k /= 100

        dx, dy, ds = self.dist(outro)
        magnitude = self.f*k

        alpha = math.atan2(dy, dx)

        deltax = self.x + magnitude*dx  # int(85 * math.cos(alpha))
        deltay = self.y + magnitude*dy  # int(85 * math.sin(alpha))

        comp = math.sqrt(deltax**2 + deltay**2)
        arrowWidth = max(1, int(magnitude/5))

        length = 15

        r1x = length*math.cos(alpha - math.pi/4)
        r1y = length*math.sin(alpha - math.pi/4)

        r2x = length*math.cos(alpha - 3*math.pi/4)
        r2y = length*math.sin(alpha - 3*math.pi/4)

        if comp > self.scale and self.arrows:
            pygame.draw.line(tela, COLOR, (self.x, self.y), (deltax, deltay))
            pygame.draw.line(tela, COLOR, (deltax, deltay), (deltax - r1x, deltay - r1y), arrowWidth)
            pygame.draw.line(tela, COLOR, (deltax, deltay), (deltax + r2x, deltay + r2y), arrowWidth)

    def drawSpeed(self):
        vx = self.vx
        vy = self.vy
        vt = math.sqrt(vx**2 + vy**2)

        magnitude = vt * self.c
        deltax = self.x + magnitude*vx
        deltay = self.y + magnitude*vy
        comp = math.sqrt(deltax**2 + deltay**2)

        length = 15

        alpha = math.atan2(vy, vx) - math.pi/4
        theta = math.atan2(vy, vx) - 3*math.pi/4

        r1x = length*math.cos(alpha)
        r1y = length*math.sin(alpha)

        r2x = length*math.cos(theta)
        r2y = length*math.sin(theta)

        if comp > self.scale and self.arrows:
            pygame.draw.line(tela, WHITE, (self.x, self.y), (deltax, deltay))
            pygame.draw.line(tela, WHITE, (deltax, deltay), (deltax - r1x, deltay - r1y), )
            pygame.draw.line(tela, WHITE, (deltax, deltay), (deltax + r2x, deltay + r2y), )

    def checkPress(self, mx, my):
        if self.rect.collidepoint(mx, my):
            self.collide = True
        else:
            self.collide = False

    def unexist(self, x):
        self.EXIST = not x


# =-=-=-=-= FUNÇÕES =-=-=-=-=

def updateCorpos(mx, my):
    for corpo in corposHandler["objects"]:
        corpo.checkPress(mx, my)
        corpo.ax = 0.0
        corpo.ay = 0.0
        if corpo.EXIST:
            for outro in corposHandler["objects"]:
                if outro != corpo and outro.EXIST:
                    corpo.gravidade(outro)
                    # if corpo.name == "terra" and outro.name == "marte":
                    #     pygame.draw.line(tela, WHITE, (corpo.x, corpo.y), (outro.x, outro.y))
                    if corpo.collisionCheck(outro):
                        if outro.massa > corpo.massa*100:
                            corpo.EXIST = False
                            outro.massa += corpo.massa
                            outro.scale *= 1.1
                            outro.renderStuff(outro.scale)
                        elif corpo.massa > outro.massa * 100:
                            outro.EXIST = False
                            corpo.massa += outro.massa
                            corpo.scale *= 1.1
                            corpo.renderStuff(corpo.scale)
                        else:
                            corpo.EXIST = False
                            outro.EXIST = False
        #if corpo.name == "terra":
            #print(corpo.massa)
        if not PAUSE:
            corpo.move()

def desenharCorpos():
    for corpo in corposHandler["objects"]:
        if corpo.EXIST:
            if not corpo.BLACKHOLE:
                corpo.rect.x = int(corpo.x) - corpo.scale/2
                corpo.rect.y = int(corpo.y) - corpo.scale/2
            else:
                corpo.rect.x = int(corpo.x) - corpo.scale*1.68/2
                corpo.rect.y = int(corpo.y) - corpo.scale/2
            tela.blit(corpo.img, corpo.rect)
            #print(corpo.Oname + ": " + str(corpo.BLACKHOLE))
        elif corpo.canExplode:
            explosion.x = corpo.x
            explosion.y = corpo.y
            explosion.loadAll(corpo.scale*1.5, corpo)

def RESET():
    global f
    for corpo in corposHandler["objects"]:
        corpo.initialize()
    f = 0

def pauseFun(x):
    global PAUSE
    PAUSE = not x

def desenharOrbitas():
    for corpo in corposHandler["objects"]:
        if corpo.EXIST and len(corpo.path) > 1 and corpo.showOrbit:
            pygame.draw.lines(tela, colors_list[corposHandler["objects"].index(corpo)], False, corpo.path, 2)

def setDrawOrbits(x):
    for corpo in corposHandler["objects"]:
        corpo.showOrbit = x

def setDrawSetas(x):
    for c in corposHandler["objects"]:
        c.arrows = x

def setsistemasolar():
    global GAMESTATE, MOON, f
    GAMESTATE = "SOLAR_SYSTEM"
    criarSistemaSolar()
    MOON = False
    f = 0

def setmoonearth():
    global GAMESTATE, MOON, f
    GAMESTATE = "TERRA_LUA"
    criarTerraLua()
    MOON = True
    f = 0

def criarSistemaSolar():
    print("Carregando imagens e corpos...")
    global corposHandler, sol, mercurio, venus, terra, marte, jupiter, saturno, urano, netuno
    corposHandler["objects"].clear()
    corposHandler["names"].clear()
    corposHandler["selected"] = None

    sol = Corpo("sol", SUN_MASS, 0, 100)

    mercurio = Corpo("mercurio", 7, 100, 15, sol)

    venus = Corpo("venus", 9, 150, 23, sol)

    terra = Corpo("terra", 10, 200, 25, sol)

    marte = Corpo("marte", 7, 300, 25, sol)

    jupiter = Corpo("jupiter", 20, 390, 50, sol)

    saturno = Corpo("saturno", 15, 470, 40, sol)

    urano = Corpo("urano", 13, 520, 35, sol)

    netuno = Corpo("netuno", 12, 570, 30, sol)

def criarTerraLua():
    print("Carregando imagens e corpos...")
    global corposHandler, sol, terra, lua
    corposHandler["objects"].clear()
    corposHandler["names"].clear()
    corposHandler["selected"] = None

    SUN_MASS = 1000

    # Sol no centro
    sol = Corpo("sol", SUN_MASS, 0, 100)

    # Terra orbitando o Sol
    terra = Corpo("terra", 60, 500, 25, sol)

    # Lua orbitando a Terra — perto da Terra, não do Sol
    lua = Corpo("lua", 1, 50, 12, terra)

# =-=-=-=-= CORPOS HANDLER =-=-=-=-=
corposHandler = {
    "objects": [],
    "names": [],
    "selected": None
}

# =-=-=-=-= BOTOES =-=-=-=-=
pause = Button("pause", 70, [IDEALX - 100, 25], True, pauseFun)
reset = Button("reset", 70, [IDEALX - 200, 25], False, RESET)
orbits = Button("orbit", 70, [IDEALX - 300, 25], True, setDrawOrbits)
arrows = Button("arrows", 70, [IDEALX - 400, 25], True, setDrawSetas)

sistemasolar = Button("solarsystem", 150, [cx - 175, cy-75], False, setsistemasolar, alwaysrender=True)
terralua = Button("terralua", 150, [cx + 25, cy-75], False, setmoonearth, alwaysrender=True)

timeControler = Slider([300, 20], 1, [40, IDEALY - 40], 0.1, "Escala do Tempo:")
print(sliders)
TIMES = Texto(FONT, str(TIME_SCALE), WHITE, [255, IDEALY - 80])

CRONOS = Texto(FONT, "0", WHITE, [IDEALX - 300, IDEALY - 40])

explosion = Imagem("explosion", 50, [0, 0], True)

rodando = True
print("Rodando")
while rodando:
    mouse = False
    mx, my = pygame.mouse.get_pos()
    tela.fill(BLACK)

    if GAMESTATE == "MENU":

        for i in BUTTONS:
            if i.auto and i.render:
                i.currentimg.loadAll()
            i.checkPress(mx, my)
            if not i.collide:
                i.unpress()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            if evento.type == pygame.MOUSEBUTTONUP:
                for b in BUTTONS:
                    if b.collide:
                        b.press()

    elif GAMESTATE == "SOLAR_SYSTEM" or GAMESTATE == "TERRA_LUA":
        for s in sliders:
            if s.rect.collidepoint(mx, my):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                if pygame.mouse.get_pressed(num_buttons=3)[0]:
                    s.updateBall(mx)
            else:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_CROSSHAIR)
            s.draw()

        TIME_SCALE = max(round(10*timeControler.value, 1), 0.1)
        TIMES.text = str(TIME_SCALE)

        TIMES.render()

        CRONOS.text = str(round(f/conv, 1)) + " anos terrestres"
        CRONOS.render()

        desenharOrbitas()
        updateCorpos(mx, my)
        desenharCorpos()

        for i in BUTTONS:
            if i.auto and not i.render:
                i.currentimg.loadAll()
            i.checkPress(mx, my)
            if not i.collide:
                i.unpress()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            if evento.type == pygame.MOUSEBUTTONUP:
                #mouse = True
                for b in BUTTONS:
                    if b.collide:
                        b.press()
                for c in corposHandler["objects"]:
                    if c.collide:
                        corposHandler["selected"] = c

        if corposHandler["selected"]:
            s = corposHandler["selected"]
            if s.slider.rect.collidepoint(mx, my):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                if pygame.mouse.get_pressed(num_buttons=3)[0]:
                    s.slider.updateBall(mx)
            else:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_CROSSHAIR)
            s.button.currentimg.loadAll()
            s.slider.draw()


        deltaTime = clock.tick(frames) / 1000
        if not PAUSE:
            f += 1*TIME_SCALE

    else:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False

    pygame.display.update()
pygame.quit()
