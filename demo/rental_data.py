"""Fictional rental details and owner-panel samples. Nothing here describes a real place or person."""

_REQUIREMENTS = ["Mayoría de edad", "Ingreso de ejemplo de 2.5 veces la renta", "Referencias (en esta demo no se piden)"]


def _rental(available, min_months, deposit, utilities, internet, parking, includes, excludes, rules, nearby):
    return {"available": available, "minMonths": min_months, "deposit": deposit, "utilities": utilities,
            "internet": internet, "parkingFee": parking, "includes": includes, "excludes": excludes,
            "rules": dict(zip(("Mascotas", "Fumar", "Visitas", "Ruido"), rules)),
            "requirements": _REQUIREMENTS, "nearby": [list(n) for n in nearby]}


# Monthly amounts in CAD. The deposit equals one month of rent.
RENTALS = {
    "cedar-townhouse": _rental(
        "2027-02-01", 12, 3_150, 210, 70, 0,
        ["Lavadora y secadora", "Patio privado", "Un lugar de estacionamiento"],
        ["Luz, agua y calefacción", "Internet", "Muebles"],
        ("Se consideran, máximo 2", "No dentro de la casa", "Permitidas; de noche máximo 3 días seguidos", "Silencio de 11 pm a 7 am"),
        (("Parada de tren ligero Arce", "250 m"), ("Súper La Canasta", "400 m"), ("Parque del Molino", "600 m"))),
    "coral-terrace": _rental(
        "2027-01-15", 12, 2_480, 140, 65, 0,
        ["Muebles", "Conserje", "Terraza en la azotea", "Lugar para bicicleta"],
        ["Luz y agua", "Internet", "Estacionamiento"],
        ("Permitidas, una mascota pequeña", "Prohibido, también en el balcón", "Registro en conserjería de ejemplo", "Silencio de 10 pm a 7 am"),
        (("Tranvía Bahía", "150 m"), ("Mercado Faro", "350 m"), ("Paseo del Lago", "200 m"))),
    "garden-studio": _rental(
        "2027-01-05", 6, 1_690, 0, 55, 0,
        ["Muebles", "Luz, agua y calefacción", "Jardín compartido", "Lugar para bicicleta"],
        ["Internet", "Estacionamiento", "Lavandería privada"],
        ("No se permiten", "Prohibido en todo el inmueble", "Permitidas hasta las 11 pm", "Silencio de 10 pm a 8 am"),
        (("Parada de autobús Helecho", "120 m"), ("Súper Verde", "300 m"), ("Jardines de la Plaza", "450 m"))),
    "courtyard-flat": _rental(
        "2027-03-01", 12, 2_150, 130, 60, 0,
        ["Lavadora y secadora", "Bodega", "Acceso al patio"],
        ["Luz y agua", "Internet", "Muebles", "Estacionamiento"],
        ("Permitidas", "Solo en el patio exterior", "Permitidas", "Silencio de 11 pm a 7 am en el patio"),
        (("Estación Bodegas", "500 m"), ("Mercado del Barrio", "200 m"), ("Parque Ladrillo", "350 m"))),
}

# Sample owner panel: interest is visits to the listing per week.
OWNER_UNITS = [
    {"name": "Depa Roble (ejemplo)", "status": "published", "visits": 3, "interest": [12, 18, 15, 22, 27, 31]},
    {"name": "Loft Cobre (ejemplo)", "status": "paused", "visits": 0, "interest": [20, 17, 11, 8, 3, 0]},
    {"name": "Estudio Sauce (ejemplo)", "status": "published", "visits": 0, "interest": [5, 9, 8, 14, 13, 16]},
]
