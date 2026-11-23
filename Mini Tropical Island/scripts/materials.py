"""TROPICO — Mini Island palette and flat low-poly materials.

Every material is a simple Principled BSDF with a single flat colour, tuned for
the bright tropical daylight setup.  Colours are authored as sRGB hex values and
converted to linear so the render matches the art-direction palette.
"""

import bpy

# ---------------------------------------------------------------- colour utils
def _srgb_to_linear(c):
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def hex_rgb(value):
    value = value.lstrip("#")
    r = int(value[0:2], 16) / 255.0
    g = int(value[2:4], 16) / 255.0
    b = int(value[4:6], 16) / 255.0
    return tuple(_srgb_to_linear(c) for c in (r, g, b))


# ---------------------------------------------------------------- palette
PALETTE = {
    # ocean + water
    "ocean_deep": "#086180",
    "ocean": "#1BB2C5",
    "ocean_light": "#5EDFD8",
    "shallow": "#6FE8DC",
    "lagoon": "#3FCAC8",
    "foam": "#F7FBF6",
    "waterfall": "#A6DDE8",
    # land
    "sand": "#F0D79E",
    "sand_light": "#F8E6B6",
    "sand_wet": "#D6B87E",
    "grass": "#4D9B50",
    "grass_light": "#68B85A",
    "grass_dark": "#367B3D",
    "rock": "#6F6C78",
    "rock_light": "#8D8894",
    "rock_dark": "#4E4C58",
    "rock_warm": "#7C6A5F",
    "earth": "#7A5B45",
    # timber
    "wood": "#95613E",
    "wood_light": "#B57A4F",
    "wood_dark": "#6C432A",
    "wood_pale": "#C99A64",
    # architecture
    "roof_blue": "#4A97D0",
    "roof_blue_dark": "#2F6FA8",
    "lighthouse_red": "#D94E45",
    "lighthouse_red_dark": "#AF3B39",
    "ivory": "#F4E8CF",
    "white": "#FBF8EF",
    "metal": "#3D4048",
    "glass": "#1D4653",
    "lantern": "#FFD98A",
    # vegetation
    "palm": "#77B84E",
    "palm_light": "#9BD35F",
    "palm_dark": "#4E9B3F",
    "leaf": "#4D9B50",
    "leaf_light": "#70BE5E",
    "leaf_dark": "#2F7439",
    "flower_pink": "#F26D92",
    "flower_red": "#E8494B",
    "flower_yellow": "#F6C94B",
    "trunk": "#9A6A45",
    "trunk_light": "#B78A5D",
    # characters / animals
    "skin": "#E9B58E",
    "skin_dark": "#C98E6C",
    "coral": "#F07A5F",
    "navy": "#27405C",
    "khaki": "#CBA36B",
    "teal": "#2E7F7A",
    "capybara": "#8A5A3B",
    "capybara_dark": "#63402A",
    "crab": "#E4573F",
    "turtle_shell": "#4F6B4A",
    "turtle_shell_light": "#6B875E",
    "turtle_skin": "#8FAE72",
    "bird": "#F7F5EC",
    "beak": "#F2B84B",
    "eye": "#24211F",
    # boat / sail
    "sail": "#F6F2E6",
    "sail_blue": "#317FC4",
    "hull_white": "#F2EEE2",
}


# ---------------------------------------------------------------- material maker
def _flat(name, hex_value, roughness=0.55, metallic=0.0, emission=None,
          emission_strength=0.0, coat=0.0, alpha=1.0, ior=1.45):
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    c = hex_rgb(hex_value)
    bsdf.inputs["Base Color"].default_value = (*c, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["IOR"].default_value = ior
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.12
    if emission is not None:
        e = hex_rgb(emission)
        bsdf.inputs["Emission Color"].default_value = (*e, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        m.blend_method = "BLEND"
        m.use_backface_culling = False
    m.diffuse_color = (*c, alpha)
    m.roughness = roughness
    return m


def _water_material(name):
    """Turquoise depth gradient driven by distance from the island centre."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (620, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (320, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-760, 120)
    length = nt.nodes.new("ShaderNodeVectorMath"); length.location = (-560, 140)
    length.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], length.inputs[0])
    div = nt.nodes.new("ShaderNodeMath"); div.location = (-380, 160)
    div.operation = "DIVIDE"
    div.inputs[1].default_value = 15.5
    nt.links.new(length.outputs["Value"], div.inputs[0])

    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.location = (-180, 160)
    ramp.color_ramp.interpolation = "EASE"
    ramp.color_ramp.elements[0].position = 0.10
    ramp.color_ramp.elements[0].color = (*hex_rgb(PALETTE["shallow"]), 1.0)
    ramp.color_ramp.elements[1].position = 1.00
    ramp.color_ramp.elements[1].color = (*hex_rgb(PALETTE["ocean_deep"]), 1.0)
    mid = ramp.color_ramp.elements.new(0.38)
    mid.color = (*hex_rgb(PALETTE["ocean_light"]), 1.0)
    mid2 = ramp.color_ramp.elements.new(0.68)
    mid2.color = (*hex_rgb(PALETTE["ocean"]), 1.0)
    nt.links.new(div.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    # fine ripple bump, kept subtle because the facets carry the low-poly look
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-380, -220)
    noise.inputs["Scale"].default_value = 2.2
    noise.inputs["Detail"].default_value = 2.0
    noise.inputs["Roughness"].default_value = 0.5
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (-140, -220)
    bump.inputs["Strength"].default_value = 0.10
    bump.inputs["Distance"].default_value = 0.08
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.16
    bsdf.inputs["IOR"].default_value = 1.33
    bsdf.inputs["Coat Weight"].default_value = 0.30
    bsdf.inputs["Coat Roughness"].default_value = 0.06
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.45
    m.diffuse_color = (*hex_rgb(PALETTE["ocean"]), 1.0)
    return m


def create_materials():
    M = {}
    specs = {
        # name: (hex, roughness, metallic, emission, strength, coat)
        "ocean": None,
        "ocean_light": (PALETTE["ocean_light"], 0.18, 0.0, PALETTE["ocean_light"], 0.0, 0.25),
        "shallow": (PALETTE["shallow"], 0.20, 0.0, PALETTE["shallow"], 0.0, 0.20),
        "lagoon": (PALETTE["lagoon"], 0.16, 0.0, PALETTE["lagoon"], 0.0, 0.25),
        "foam": (PALETTE["foam"], 0.42, 0.0, PALETTE["foam"], 0.04, 0.0),
        "waterfall": (PALETTE["waterfall"], 0.30, 0.0, "#CFEFF2", 0.0, 0.0),
        "sand": (PALETTE["sand"], 0.82, 0.0, None, 0.0, 0.0),
        "sand_light": (PALETTE["sand_light"], 0.80, 0.0, None, 0.0, 0.0),
        "sand_wet": (PALETTE["sand_wet"], 0.55, 0.0, None, 0.0, 0.10),
        "grass": (PALETTE["grass"], 0.78, 0.0, None, 0.0, 0.0),
        "grass_light": (PALETTE["grass_light"], 0.76, 0.0, None, 0.0, 0.0),
        "grass_dark": (PALETTE["grass_dark"], 0.80, 0.0, None, 0.0, 0.0),
        "rock": (PALETTE["rock"], 0.86, 0.0, None, 0.0, 0.0),
        "rock_light": (PALETTE["rock_light"], 0.84, 0.0, None, 0.0, 0.0),
        "rock_dark": (PALETTE["rock_dark"], 0.88, 0.0, None, 0.0, 0.0),
        "rock_warm": (PALETTE["rock_warm"], 0.86, 0.0, None, 0.0, 0.0),
        "earth": (PALETTE["earth"], 0.92, 0.0, None, 0.0, 0.0),
        "wood": (PALETTE["wood"], 0.62, 0.0, None, 0.0, 0.04),
        "wood_light": (PALETTE["wood_light"], 0.60, 0.0, None, 0.0, 0.04),
        "wood_dark": (PALETTE["wood_dark"], 0.66, 0.0, None, 0.0, 0.0),
        "wood_pale": (PALETTE["wood_pale"], 0.62, 0.0, None, 0.0, 0.0),
        "roof_blue": (PALETTE["roof_blue"], 0.32, 0.05, None, 0.0, 0.25),
        "roof_blue_dark": (PALETTE["roof_blue_dark"], 0.36, 0.05, None, 0.0, 0.15),
        "lighthouse_red": (PALETTE["lighthouse_red"], 0.44, 0.0, None, 0.0, 0.10),
        "lighthouse_red_dark": (PALETTE["lighthouse_red_dark"], 0.50, 0.0, None, 0.0, 0.0),
        "ivory": (PALETTE["ivory"], 0.48, 0.0, None, 0.0, 0.05),
        "white": (PALETTE["white"], 0.44, 0.0, None, 0.0, 0.08),
        "metal": (PALETTE["metal"], 0.34, 0.55, None, 0.0, 0.0),
        "glass": (PALETTE["glass"], 0.10, 0.25, None, 0.0, 0.45),
        "lantern": (PALETTE["lantern"], 0.16, 0.0, PALETTE["lantern"], 1.6, 0.0),
        "palm": (PALETTE["palm"], 0.62, 0.0, None, 0.0, 0.0),
        "palm_light": (PALETTE["palm_light"], 0.60, 0.0, None, 0.0, 0.0),
        "palm_dark": (PALETTE["palm_dark"], 0.66, 0.0, None, 0.0, 0.0),
        "leaf": (PALETTE["leaf"], 0.62, 0.0, None, 0.0, 0.0),
        "leaf_light": (PALETTE["leaf_light"], 0.60, 0.0, None, 0.0, 0.0),
        "leaf_dark": (PALETTE["leaf_dark"], 0.66, 0.0, None, 0.0, 0.0),
        "flower_pink": (PALETTE["flower_pink"], 0.52, 0.0, None, 0.0, 0.0),
        "flower_red": (PALETTE["flower_red"], 0.52, 0.0, None, 0.0, 0.0),
        "flower_yellow": (PALETTE["flower_yellow"], 0.48, 0.0, PALETTE["flower_yellow"], 0.15, 0.0),
        "trunk": (PALETTE["trunk"], 0.76, 0.0, None, 0.0, 0.0),
        "trunk_light": (PALETTE["trunk_light"], 0.74, 0.0, None, 0.0, 0.0),
        "skin": (PALETTE["skin"], 0.58, 0.0, None, 0.0, 0.0),
        "skin_dark": (PALETTE["skin_dark"], 0.60, 0.0, None, 0.0, 0.0),
        "coral": (PALETTE["coral"], 0.60, 0.0, None, 0.0, 0.0),
        "navy": (PALETTE["navy"], 0.66, 0.0, None, 0.0, 0.0),
        "khaki": (PALETTE["khaki"], 0.72, 0.0, None, 0.0, 0.0),
        "teal": (PALETTE["teal"], 0.62, 0.0, None, 0.0, 0.0),
        "capybara": (PALETTE["capybara"], 0.78, 0.0, None, 0.0, 0.0),
        "capybara_dark": (PALETTE["capybara_dark"], 0.80, 0.0, None, 0.0, 0.0),
        "crab": (PALETTE["crab"], 0.52, 0.0, None, 0.0, 0.10),
        "turtle_shell": (PALETTE["turtle_shell"], 0.58, 0.0, None, 0.0, 0.15),
        "turtle_shell_light": (PALETTE["turtle_shell_light"], 0.60, 0.0, None, 0.0, 0.0),
        "turtle_skin": (PALETTE["turtle_skin"], 0.64, 0.0, None, 0.0, 0.0),
        "bird": (PALETTE["bird"], 0.55, 0.0, None, 0.0, 0.0),
        "beak": (PALETTE["beak"], 0.44, 0.0, None, 0.0, 0.0),
        "eye": (PALETTE["eye"], 0.30, 0.0, None, 0.0, 0.12),
        "sail": (PALETTE["sail"], 0.62, 0.0, None, 0.0, 0.0),
        "sail_blue": (PALETTE["sail_blue"], 0.58, 0.0, None, 0.0, 0.0),
        "hull_white": (PALETTE["hull_white"], 0.40, 0.0, None, 0.0, 0.18),
    }
    for name, spec in specs.items():
        if name == "ocean":
            M[name] = _water_material("MAT_OCEAN")
            continue
        hexv, rough, metal, emit, estr, coat = spec
        M[name] = _flat("MAT_" + name.upper(), hexv, rough, metal, emit, estr, coat)
    return M
