"""Spanish copy and demo-only fields for the static demo. Everything here is fictional."""

KINDS = {"House": "Planta completa", "Condo": "Condominio", "Townhouse": "Dúplex", "Loft": "Loft", "Studio": "Estudio"}


def _extra(days, x, y, furnished, pets, parking, summary, alt, features, old_price=None):
    return {"days": days, "x": x, "y": y, "furnished": furnished, "pets": pets, "parking": parking,
            "summary": summary, "alt": alt, "features": features, "oldPrice": old_price}


# x, y: invented positions on the illustrated 600 x 360 map.
EXTRAS = {
    "pavilion-house": _extra(
        4, 105, 85, False, True, True,
        "Depa amplio con muros de vidrio, terraza con alberca y un espacio abierto que sale directo al jardín.",
        "Edificio blanco de dos pisos con muros de vidrio y terraza con alberca bajo un cielo azul",
        ["Alberca climatizada", "Dos lugares de estacionamiento", "Estudio para trabajar", "Bomba de calor"]),
    "valley-view-suite": _extra(
        19, 345, 75, False, False, True,
        "Departamento esquinero en el último piso, con sala soleada y terraza privada frente al valle.",
        "Sala con sillones verdes que se abre a una terraza con vista al valle",
        ["Terraza privada", "Estacionamiento subterráneo", "Gimnasio", "Bodega"], 2_800),
    "cedar-townhouse": _extra(
        2, 100, 235, False, True, True,
        "Dúplex de esquina con recámaras de madera, patio privado y el tren ligero a pocos pasos.",
        "Recámara con paneles de madera, dos camas blancas y un tapete azul",
        ["Unidad de esquina", "Patio privado", "Lavandería en la unidad", "Acepta mascotas"]),
    "heritage-manor": _extra(
        33, 405, 130, False, True, True,
        "Depa en un edificio de piedra de 1890 restaurado, con ventanales, jardín y fuente.",
        "Edificio histórico de piedra con ventanales y una fuente en el jardín delantero",
        ["Patrimonio histórico", "Biblioteca", "Cava", "Jardín con fuente"]),
    "coral-terrace": _extra(
        11, 500, 300, True, True, False,
        "Departamento de una recámara con balcón de vidrio y vista a la ciudad, cerca del paseo junto al lago.",
        "Sala con sillón azul y un balcón lleno de plantas frente a torres de la ciudad",
        ["Balcón", "Conserje", "Terraza en la azotea", "Estacionamiento de bicicletas"], 2_600),
    "gallery-loft": _extra(
        26, 435, 250, False, False, True,
        "Loft en un edificio industrial convertido: ventanales de acero, piso de madera y techos de más de cuatro metros.",
        "Sala de un loft con ventanales de marco de acero, piso de madera y sillón de piel",
        ["Ventanales altos", "Piso de madera", "Conserje", "Estacionamiento"]),
    "garden-studio": _extra(
        1, 175, 125, True, False, False,
        "Estudio amueblado con rincón de lectura y jardín compartido, cerca de las universidades y los cafés.",
        "Estudio luminoso con cama en un nicho, libreros, guitarra y mesa de comedor",
        ["Amueblado", "Servicios incluidos", "Jardín compartido", "Estacionamiento de bicicletas"]),
    "skyline-tower": _extra(
        8, 530, 230, False, False, True,
        "Departamento en el piso 21 con ventanales de piso a techo, sala abierta y acceso al pasaje subterráneo.",
        "Sala abierta con sillón morado junto a ventanales de piso a techo",
        ["Piso 21", "Salón para residentes", "Alberca", "Seguridad 24 horas"], 3_300),
    "courtyard-flat": _extra(
        6, 185, 270, False, True, False,
        "Departamento tranquilo frente a un patio interior en una antigua bodega de piedra, cerca del mercado.",
        "Edificio antiguo de piedra alrededor de un patio empedrado con mesas",
        ["Vista al patio", "Techos altos", "Lavandería en la unidad", "Bodega"]),
}

# The demo is rentals only: monthly rents and names for listings the Flask app offers for sale.
RENT = {"pavilion-house": 6_900, "valley-view-suite": 2_650, "heritage-manor": 7_800, "gallery-loft": 3_600, "skyline-tower": 3_100}
# Apartment-sized floor areas (165 and 210 m2) for the two listings that are houses in the Flask app.
SQFT = {"pavilion-house": 1_776, "heritage-manor": 2_260}
TITLES = {"pavilion-house": "Depa Pavilion", "cedar-townhouse": "Cedar Row Dúplex", "heritage-manor": "Ashgrove Heritage"}
