"""CHK3 · Monta a cena de teste no Blender (Cycles) e gera os renders pedidos.

Cópia de chk2/scripts/01_cena_e_renders.py com três mudanças, e nenhuma na cena
nem na configuração do Cycles:
  1. backend da GPU: OptiX (NVIDIA) em vez de Metal (Apple);
  2. a lista de renders vem da linha de comando (--trabalhos nome:spp:seed,...);
  3. saídas em chk3/renders e chk3/resultados/tempos_render_<rotulo>.json.
Acréscimo do CHK3: --cena 2 monta a segunda cena (montar_cena_2); sem --cena, a cena é a
do CHK2, sem mudança.

Uso (a partir da raiz do repositório):
    blender -b --factory-startup -P chk3/scripts/01_renders.py --         --trabalhos teste_0001spp_s0:1:0,ref_4096spp_s1:4096:1 --repeticoes 3 --rotulo base

Protocolo (README da equipe, inspirado em Li, Wu e Chuang, 2012):
    testes      1, 4, 16, 64 SPP   seed 0   condições avaliadas
    calibração  16 SPP             seed 2   escolha dos parâmetros dos filtros
    referência  4096 SPP           seed 1   "verdade aproximada"
    extra       256 SPP            seed 0   ponto adicional da curva sem filtro (fora das 16 condições)

Fixos em todos os renders: cena, câmera, resolução, materiais, luz, número de
quiques, clamping, pixel filter e transformação de cor. Denoiser e amostragem
adaptativa desligados. Saída: PNG RGB de 16 bits + resultados/tempos_render.json.
"""
import json
import math
import os
import platform
import statistics
import sys
import time

import bpy

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)  # chk3/
RENDERS = os.path.join(RAIZ, "renders")
RESULTADOS = os.path.join(RAIZ, "resultados")
os.makedirs(RENDERS, exist_ok=True)
os.makedirs(RESULTADOS, exist_ok=True)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DISPOSITIVO = argv[argv.index("--dispositivo") + 1] if "--dispositivo" in argv else "GPU"
REPETICOES = int(argv[argv.index("--repeticoes") + 1]) if "--repeticoes" in argv else 3
ROTULO = argv[argv.index("--rotulo") + 1] if "--rotulo" in argv else "base"
REPETIR_ATE = int(argv[argv.index("--repetir-ate") + 1]) if "--repetir-ate" in argv else 256
CENA = int(argv[argv.index("--cena") + 1]) if "--cena" in argv else 1

LARGURA, ALTURA = 960, 540

PREVIA = os.environ.get("PREVIA") == "1"

def _ler_trabalhos():
    if "--trabalhos" not in argv:
        raise SystemExit("informe --trabalhos nome:spp:seed[,nome:spp:seed...]")
    lista = []
    for item in argv[argv.index("--trabalhos") + 1].split(","):
        nome, spp, seed = item.split(":")
        lista.append((nome, int(spp), int(seed), "chk3"))
    return lista


TRABALHOS = _ler_trabalhos()


# --------------------------------------------------------------------------- cena
def limpar():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    for bloco in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
        for item in list(bloco):
            bloco.remove(item)


def material(nome, cor=(0.8, 0.8, 0.8), rugosidade=0.5, metal=0.0, transmissao=0.0, ior=1.45):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*cor, 1.0)
    bsdf.inputs["Roughness"].default_value = rugosidade
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Transmission Weight"].default_value = transmissao
    bsdf.inputs["IOR"].default_value = ior
    return m, bsdf


def material_xadrez(nome, escala, cor1, cor2):
    m, bsdf = material(nome, rugosidade=0.6)
    nos, links = m.node_tree.nodes, m.node_tree.links
    coord = nos.new("ShaderNodeTexCoord")
    xadrez = nos.new("ShaderNodeTexChecker")
    xadrez.inputs["Scale"].default_value = escala
    xadrez.inputs["Color1"].default_value = (*cor1, 1)
    xadrez.inputs["Color2"].default_value = (*cor2, 1)
    links.new(coord.outputs["UV"], xadrez.inputs["Vector"])
    links.new(xadrez.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def material_tijolo(nome, escala):
    m, bsdf = material(nome, rugosidade=0.8)
    nos, links = m.node_tree.nodes, m.node_tree.links
    coord = nos.new("ShaderNodeTexCoord")
    tijolo = nos.new("ShaderNodeTexBrick")
    tijolo.inputs["Scale"].default_value = escala
    tijolo.inputs["Color1"].default_value = (0.55, 0.22, 0.12, 1)
    tijolo.inputs["Color2"].default_value = (0.42, 0.16, 0.09, 1)
    tijolo.inputs["Mortar"].default_value = (0.75, 0.73, 0.70, 1)
    tijolo.inputs["Mortar Size"].default_value = 0.015
    links.new(coord.outputs["UV"], tijolo.inputs["Vector"])
    links.new(tijolo.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def plano(nome, loc, rot, escala, mat):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = nome
    obj.scale = escala
    obj.data.materials.append(mat)
    return obj


def montar_cena():
    limpar()
    L, P, H = 3.0, 3.0, 2.6  # largura, profundidade, altura da sala
    branco, _ = material("branco", (0.75, 0.75, 0.75), 0.9)
    vermelho, _ = material("vermelho", (0.65, 0.06, 0.05), 0.9)
    verde, _ = material("verde", (0.10, 0.45, 0.08), 0.9)
    piso = material_xadrez("piso_xadrez", 24.0, (0.85, 0.85, 0.85), (0.08, 0.08, 0.08))
    fundo = material_tijolo("parede_tijolo", 6.0)
    vidro, _ = material("vidro", (1, 1, 1), 0.0, transmissao=1.0, ior=1.5)
    metal, _ = material("metal", (0.9, 0.75, 0.45), 0.15, metal=1.0)
    difuso_azul, _ = material("azul", (0.15, 0.25, 0.7), 0.5)

    plano("piso", (0, 0, 0), (0, 0, 0), (L, P, 1), piso)
    plano("teto", (0, 0, H), (math.pi, 0, 0), (L, P, 1), branco)
    plano("fundo", (0, P / 2, H / 2), (math.pi / 2, 0, 0), (L, H, 1), fundo)
    plano("esquerda", (-L / 2, 0, H / 2), (0, math.pi / 2, 0), (H, P, 1), vermelho)
    plano("direita", (L / 2, 0, H / 2), (0, -math.pi / 2, 0), (H, P, 1), verde)

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45, location=(-0.6, 0.2, 0.45), segments=96, ring_count=48)
    esfera_vidro = bpy.context.active_object
    esfera_vidro.data.materials.append(vidro)
    bpy.ops.object.shade_smooth()

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, location=(0.7, -0.3, 0.35), segments=96, ring_count=48)
    esfera_metal = bpy.context.active_object
    esfera_metal.data.materials.append(metal)
    bpy.ops.object.shade_smooth()

    bpy.ops.mesh.primitive_cube_add(size=0.6, location=(0.35, 0.75, 0.6), rotation=(0, 0, math.radians(25)))
    cubo = bpy.context.active_object
    cubo.scale = (1, 1, 2)
    cubo.data.materials.append(difuso_azul)

    # Luz de área pequena no teto: boa parte da cena é iluminada só indiretamente,
    # o que gera o ruído de Monte Carlo que queremos estudar.
    bpy.ops.object.light_add(type="AREA", location=(0, 0, H - 0.01))
    luz = bpy.context.active_object
    luz.data.shape = "SQUARE"
    luz.data.size = 0.45
    luz.data.energy = 70.0

    bpy.ops.object.camera_add(location=(0, -5.2, 1.25), rotation=(math.radians(87), 0, 0))
    cam = bpy.context.active_object
    cam.data.lens = 38
    bpy.context.scene.camera = cam

    mundo = bpy.context.scene.world or bpy.data.worlds.new("mundo")
    bpy.context.scene.world = mundo
    mundo.use_nodes = True
    mundo.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)


def montar_cena_2():
    """Segunda cena (CHK3): mesma sala e câmera, mas posições, materiais, texturas e luz diferentes.

    Serve só para ver se a ordem dos filtros se mantém; os parâmetros dos filtros não mudam.
    """
    limpar()
    L, P, H = 3.0, 3.0, 2.6
    branco, _ = material("branco", (0.70, 0.70, 0.68), 0.9)
    azul_parede, _ = material("azul_parede", (0.08, 0.18, 0.55), 0.9)
    amarelo, _ = material("amarelo", (0.70, 0.55, 0.08), 0.9)
    # textura: xadrez mais fino e em tons de madeira no piso; listras (Wave) na parede do fundo
    piso = material_xadrez("piso_xadrez_fino", 40.0, (0.60, 0.42, 0.25), (0.22, 0.12, 0.06))
    fundo, bsdf_fundo = material("parede_listras", rugosidade=0.7)
    nos, links = fundo.node_tree.nodes, fundo.node_tree.links
    coord = nos.new("ShaderNodeTexCoord")
    onda = nos.new("ShaderNodeTexWave")
    onda.inputs["Scale"].default_value = 9.0
    onda.inputs["Distortion"].default_value = 2.0
    rampa = nos.new("ShaderNodeValToRGB")
    rampa.color_ramp.elements[0].color = (0.85, 0.82, 0.75, 1)
    rampa.color_ramp.elements[1].color = (0.15, 0.30, 0.28, 1)
    links.new(coord.outputs["UV"], onda.inputs["Vector"])
    links.new(onda.outputs["Fac"], rampa.inputs["Fac"])
    links.new(rampa.outputs["Color"], bsdf_fundo.inputs["Base Color"])
    # materiais: vidro levemente fosco e colorido, cobre mais rugoso, plástico brilhante
    vidro, _ = material("vidro_fosco", (0.85, 0.95, 1.0), 0.08, transmissao=1.0, ior=1.45)
    cobre, _ = material("cobre", (0.95, 0.55, 0.40), 0.30, metal=1.0)
    plastico, _ = material("plastico_laranja", (0.85, 0.30, 0.05), 0.20)

    plano("piso", (0, 0, 0), (0, 0, 0), (L, P, 1), piso)
    plano("teto", (0, 0, H), (math.pi, 0, 0), (L, P, 1), branco)
    plano("fundo", (0, P / 2, H / 2), (math.pi / 2, 0, 0), (L, H, 1), fundo)
    plano("esquerda", (-L / 2, 0, H / 2), (0, math.pi / 2, 0), (H, P, 1), azul_parede)
    plano("direita", (L / 2, 0, H / 2), (0, -math.pi / 2, 0), (H, P, 1), amarelo)

    # posições trocadas e objetos em outros lugares
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.40, location=(0.65, -0.35, 0.40), segments=96, ring_count=48)
    esfera_vidro = bpy.context.active_object
    esfera_vidro.data.materials.append(vidro)
    bpy.ops.object.shade_smooth()

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.42, location=(-0.75, 0.45, 0.42), segments=96, ring_count=48)
    esfera_cobre = bpy.context.active_object
    esfera_cobre.data.materials.append(cobre)
    bpy.ops.object.shade_smooth()

    bpy.ops.mesh.primitive_cube_add(size=0.5, location=(-0.15, -0.55, 0.25), rotation=(0, 0, math.radians(-35)))
    cubo = bpy.context.active_object
    cubo.data.materials.append(plastico)

    # luz: duas luzes de área menores, fora do centro, com cores diferentes
    bpy.ops.object.light_add(type="AREA", location=(0.8, -0.3, H - 0.01))
    luz1 = bpy.context.active_object
    luz1.data.shape = "SQUARE"
    luz1.data.size = 0.30
    luz1.data.energy = 50.0
    luz1.data.color = (1.0, 0.85, 0.70)
    bpy.ops.object.light_add(type="AREA", location=(-0.9, 0.9, H - 0.01))
    luz2 = bpy.context.active_object
    luz2.data.shape = "SQUARE"
    luz2.data.size = 0.25
    luz2.data.energy = 25.0
    luz2.data.color = (0.75, 0.85, 1.0)

    bpy.ops.object.camera_add(location=(0, -5.2, 1.25), rotation=(math.radians(87), 0, 0))
    cam = bpy.context.active_object
    cam.data.lens = 38
    bpy.context.scene.camera = cam

    mundo = bpy.context.scene.world or bpy.data.worlds.new("mundo")
    bpy.context.scene.world = mundo
    mundo.use_nodes = True
    mundo.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)


# ----------------------------------------------------------------------- render
def configurar_render():
    cena = bpy.context.scene
    cena.render.engine = "CYCLES"
    cena.render.resolution_x = LARGURA
    cena.render.resolution_y = ALTURA
    cena.render.resolution_percentage = 100
    cena.render.use_persistent_data = False

    c = cena.cycles
    c.use_denoising = False
    c.use_preview_denoising = False
    c.use_adaptive_sampling = False
    c.use_animated_seed = False
    c.max_bounces = 12
    c.diffuse_bounces = 4
    c.glossy_bounces = 4
    c.transmission_bounces = 12
    c.transparent_max_bounces = 8
    c.sample_clamp_direct = 0.0
    c.sample_clamp_indirect = 10.0
    c.caustics_reflective = True
    c.caustics_refractive = True
    c.filter_width = 1.5  # pixel filter Blackman-Harris padrão, fixo
    if hasattr(c, "use_light_tree"):
        c.use_light_tree = True

    cena.view_settings.view_transform = "Standard"
    cena.view_settings.look = "None"
    cena.view_settings.exposure = 0.0
    cena.view_settings.gamma = 1.0
    cena.display_settings.display_device = "sRGB"

    fmt = cena.render.image_settings
    fmt.file_format = "PNG"
    fmt.color_mode = "RGB"
    fmt.color_depth = "16"
    fmt.compression = 15

    info_dispositivo = "CPU"
    if DISPOSITIVO == "GPU":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        if hasattr(prefs, "refresh_devices"):
            prefs.refresh_devices()
        else:
            prefs.get_devices()
        gpus = [d for d in prefs.devices if d.type == "OPTIX"]
        for d in prefs.devices:
            d.use = d.type == "OPTIX"
        if gpus:
            c.device = "GPU"
            info_dispositivo = "GPU OptiX: " + ", ".join(d.name for d in gpus)
        else:
            raise SystemExit("GPU OptiX não encontrada; abortado para não misturar dispositivos")
    else:
        c.device = "CPU"
    return info_dispositivo


def renderizar(caminho, spp, seed):
    cena = bpy.context.scene
    cena.cycles.samples = spp
    cena.cycles.seed = seed
    cena.render.filepath = caminho
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    return time.perf_counter() - t0


def main():
    if CENA == 1:
        montar_cena()
    else:
        montar_cena_2()
    dispositivo = configurar_render()
    nome_blend = "cena_teste_chk3.blend" if CENA == 1 else "cena2_chk3.blend"
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RAIZ, "renders", nome_blend))

    # Aquecimento: a primeira render compila os kernels; o tempo dela é descartado.
    renderizar(os.path.join(RENDERS, "_aquecimento.png"), 1, 99)
    os.remove(os.path.join(RENDERS, "_aquecimento.png"))

    if PREVIA:
        t = renderizar(os.path.join(RAIZ, "figuras", "_previa_256spp.png"), 256, 0)
        print(f"[previa] 256 spp: {t:.2f} s ({dispositivo})", flush=True)
        return

    registros = []
    for nome, spp, seed, papel in TRABALHOS:
        caminho = os.path.join(RENDERS, nome + ".png")
        n_rep = REPETICOES if spp <= REPETIR_ATE else 1
        tempos = [renderizar(caminho, spp, seed) for _ in range(n_rep)]
        reg = {
            "nome": nome, "arquivo": os.path.relpath(caminho, RAIZ), "spp": spp, "seed": seed,
            "papel": papel, "tempos_s": tempos, "tempo_mediano_s": statistics.median(tempos),
        }
        registros.append(reg)
        print(f"[render] {nome}: {reg['tempo_mediano_s']:.2f} s (repetições: {n_rep})", flush=True)

    c = bpy.context.scene.cycles
    saida = {
        "blender": bpy.app.version_string,
        "cena": CENA,
        "dispositivo": dispositivo,
        "maquina": f"{platform.machine()} {platform.platform()} | {platform.processor()}",
        "resolucao": [LARGURA, ALTURA],
        "config_fixa": {
            "denoising": c.use_denoising, "amostragem_adaptativa": c.use_adaptive_sampling,
            "max_bounces": c.max_bounces, "clamp_direto": c.sample_clamp_direct,
            "clamp_indireto": c.sample_clamp_indirect, "pixel_filter_px": c.filter_width,
            "view_transform": bpy.context.scene.view_settings.view_transform,
            "formato": "PNG RGB 16 bits",
        },
        "observacao_tempo": f"tempo de parede de bpy.ops.render.render, inclui sincronização da cena e escrita do PNG; mediana de {REPETICOES} repetições para spp <= {REPETIR_ATE} (acima disso, 1 execução); 1 render de aquecimento descartado",
        "renders": registros,
    }
    with open(os.path.join(RESULTADOS, f"tempos_render_{ROTULO}.json"), "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, indent=2)
    print("[render] concluído", flush=True)


main()
