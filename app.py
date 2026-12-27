import json
import streamlit as st
from pathlib import Path

from src.i18n import get_text
from src.local_i18n import LOCAL
from src.project_ui import UI as PROJECT_UI, render_project_ui
from src.local_places import OSMVenueProvider
from src.venue_catalog import places_for, CHECKED_ON
from src.planner import calculate_cost, generate_structured_plan, render_plan
from src.image_generator import generate_activity_image
from src.pdf_generator import (
    generate_paa_pdf,
    generate_parents_materials_pdf,
    generate_parents_authorization_pdf,
)

st.set_page_config(page_title="EduPlan AI", layout="wide")

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
THEMES_DIR = ASSETS_DIR / "themes"

theme_files = {
    "food": THEMES_DIR / "food.png",
    "history": THEMES_DIR / "history.png",
    "science": THEMES_DIR / "science.png",
    "environment": THEMES_DIR / "environment.png",
    "arts": THEMES_DIR / "arts.png",
    "heritage": THEMES_DIR / "heritage.png",
    "sport": THEMES_DIR / "sport.png",
    "technology": THEMES_DIR / "technology.png",
}

THEME_LABELS = {
    lang: dict(zip(theme_files, names))
    for lang, names in {
        "pt": ["Alimentação", "História", "Ciência", "Ambiente", "Artes", "Património", "Desporto", "Tecnologia"],
        "en": ["Food", "History", "Science", "Environment", "Arts", "Heritage", "Sport", "Technology"],
        "es": ["Alimentación", "Historia", "Ciencia", "Medio ambiente", "Artes", "Patrimonio", "Deporte", "Tecnología"],
        "fr": ["Alimentation", "Histoire", "Science", "Environnement", "Arts", "Patrimoine", "Sport", "Technologie"],
    }.items()
}

for key, default in {"language": "en", "selected_theme": "science", "result": None}.items():
    if key not in st.session_state:
        st.session_state[key] = default

NOTICES = {
    "pt": ("Não introduza nomes, contactos ou dados pessoais nos campos enviados à IA. Os documentos devem ser revistos pelo professor.", "Gerar imagem ilustrativa (pode ter custo adicional)", "Não foi possível gerar o plano. Verifique a configuração e tente novamente.", "Imagem indisponível. O plano foi mantido.", "Plano e PDFs correspondem aos dados no momento da geração. Gere novamente após editar.", "Descarregar plano JSON"),
    "en": ("Do not enter names, contacts or personal data in AI fields. Teachers must review the documents.", "Generate illustration (may incur extra cost)", "Could not generate the plan. Check configuration and try again.", "Image unavailable. Your plan was retained.", "Plan and PDFs use the inputs at generation time. Regenerate after editing.", "Download JSON plan"),
    "es": ("No introduzca nombres, contactos ni datos personales en los campos de IA. El docente debe revisar los documentos.", "Generar ilustración (puede tener un coste adicional)", "No se pudo generar el plan. Revise la configuración e inténtelo de nuevo.", "Imagen no disponible. El plan se conserva.", "El plan y los PDF corresponden a los datos al generarlos. Genere de nuevo tras editar.", "Descargar plan JSON"),
    "fr": ("Ne saisissez pas de noms, contacts ou données personnelles dans les champs IA. Les documents doivent être vérifiés par un enseignant.", "Générer une illustration (coût supplémentaire possible)", "Impossible de générer le plan. Vérifiez la configuration et réessayez.", "Image indisponible. Le plan est conservé.", "Le plan et les PDF utilisent les données au moment de la génération. Régénérez après modification.", "Télécharger le plan JSON"),
}

def inject_css():
    st.markdown(
        """
        <style>
        .section-card {
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 18px;
            padding: 18px;
            background: rgba(255,255,255,0.03);
            margin-bottom: 14px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def suggest_subjects(theme: str, language: str):
    mapping_pt = {
        "food": ["Ciências Naturais", "Português", "Cidadania e Desenvolvimento"],
        "history": ["História", "Português", "Cidadania e Desenvolvimento"],
        "science": ["Ciências Naturais", "Físico-Química", "Matemática"],
        "environment": ["Ciências Naturais", "Geografia", "Cidadania e Desenvolvimento"],
        "arts": ["Educação Visual", "Português", "História"],
        "heritage": ["História", "Português", "Educação Visual"],
        "sport": ["Educação Física", "Ciências Naturais", "Cidadania e Desenvolvimento"],
        "technology": ["TIC", "Matemática", "Ciências"],
    }

    mapping_en = {
        "food": ["Science", "Language", "Citizenship"],
        "history": ["History", "Language", "Citizenship"],
        "science": ["Science", "Math", "Technology"],
        "environment": ["Science", "Geography", "Citizenship"],
        "arts": ["Arts", "Language", "History"],
        "heritage": ["History", "Arts", "Language"],
        "sport": ["Physical Education", "Science", "Citizenship"],
        "technology": ["Technology", "Math", "Science"],
    }

    mapping_es = {
        "food": ["Ciencias Naturales", "Lengua", "Ciudadanía"],
        "history": ["Historia", "Lengua", "Ciudadanía"],
        "science": ["Ciencias", "Matemáticas", "Tecnología"],
        "environment": ["Ciencias", "Geografía", "Ciudadanía"],
        "arts": ["Artes", "Lengua", "Historia"],
        "heritage": ["Historia", "Artes", "Lengua"],
        "sport": ["Educación Física", "Ciencias", "Ciudadanía"],
        "technology": ["Tecnología", "Matemáticas", "Ciencias"],
    }

    mapping_fr = {
        "food": ["Sciences", "Langue", "Citoyenneté"],
        "history": ["Histoire", "Langue", "Citoyenneté"],
        "science": ["Sciences", "Mathématiques", "Technologie"],
        "environment": ["Sciences", "Géographie", "Citoyenneté"],
        "arts": ["Arts", "Langue", "Histoire"],
        "heritage": ["Histoire", "Arts", "Langue"],
        "sport": ["Éducation Physique", "Sciences", "Citoyenneté"],
        "technology": ["Technologie", "Mathématiques", "Sciences"],
    }

    maps = {
        "pt": mapping_pt,
        "en": mapping_en,
        "es": mapping_es,
        "fr": mapping_fr,
    }

    return maps.get(language, mapping_en).get(theme, [])


def get_theme_label(theme_key: str, language: str) -> str:
    return THEME_LABELS.get(language, THEME_LABELS["en"]).get(theme_key, theme_key.title())


def render_theme_selector(t: dict):
    st.subheader(t.get("theme", "Tema"))

    lang = st.session_state.language
    theme_options = list(theme_files.keys())
    theme_labels = THEME_LABELS[lang]

    current_index = theme_options.index(st.session_state.selected_theme)

    selected_label = st.radio(
        label=t.get("theme", "Tema"),
        options=[theme_labels[key] for key in theme_options],
        index=current_index,
        horizontal=True,
        label_visibility="collapsed",
    )

    selected_key = None
    for key, label in theme_labels.items():
        if label == selected_label:
            selected_key = key
            break

    if selected_key:
        st.session_state.selected_theme = selected_key

    image_path = theme_files[st.session_state.selected_theme]
    preview_col1, preview_col2, preview_col3 = st.columns([1.4, 1.2, 1.4])

    with preview_col2:
        if image_path.exists():
            st.image(str(image_path), width=300)

    st.caption(
        f"{t.get('selected_theme', 'Tema selecionado')}: "
        f"{theme_labels[st.session_state.selected_theme]}"
    )


def render_plan_block(plan_text: str, t: dict):
    st.subheader(t.get("generated_plan", "Plano gerado"))
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown(plan_text)
    st.markdown("</div>", unsafe_allow_html=True)


inject_css()

top_left, top_right = st.columns([6, 1])

with top_right:
    language = st.selectbox(
        "Idioma / Language",
        options=["pt", "en", "es", "fr"],
        index=["pt", "en", "es", "fr"].index(st.session_state.language),
    )
    st.session_state.language = language

t = get_text(st.session_state.language)

banner_path = ASSETS_DIR / "banner.png"
if banner_path.exists():
    st.image(str(banner_path), use_container_width=True)

st.title(t.get("app_title", "EduPlan AI"))
st.caption(t.get("app_subtitle", "Planeador inteligente de atividades educativas"))
notice = NOTICES[st.session_state.language]
st.info(notice[0])

loc = LOCAL[st.session_state.language]
st.subheader(loc["location"])
city_col, country_col = st.columns(2)
with city_col:
    city = st.text_input(loc["city"], key="planning_city", max_chars=160, help=loc["city_help"])
with country_col:
    country = st.text_input(loc["country"], key="planning_country", max_chars=160)
st.caption(loc["no_exact"])

stage_col, age_col = st.columns(2)
with stage_col:
    education_stage = st.selectbox(loc["stage"], options=loc["stages"])
with age_col:
    audience = st.text_input(loc["age"], placeholder=t["audience_age_year_placeholder"], max_chars=200)
activity_type = st.radio(loc["setting"], options=[t["activity_type_classroom"], t["activity_type_visit"]], horizontal=True)
is_visit = activity_type == t["activity_type_visit"]

project_labels = PROJECT_UI[language]
planning_mode = st.radio(project_labels[0], ["single", "project"], format_func=lambda v: project_labels[1 if v == "single" else 2], horizontal=True, key="planning_mode")
render_theme_selector(t)
selected_venue = None
if is_visit:
    with st.expander(loc["discover"], expanded=bool(city and country)):
        catalog = places_for(city, country, st.session_state.selected_theme)
        if catalog:
            st.caption(f'{loc["catalog"]} · {CHECKED_ON}')
            catalog_choice = st.selectbox(loc["choose_venue"], [None, *catalog],
                                         format_func=lambda v: loc["no_venue"] if v is None else v.name,
                                         key="catalog_venue")
            if catalog_choice:
                selected_venue = catalog_choice.context()
                st.caption(f'{loc["source"]}: {catalog_choice.source_url}')
                st.caption(loc["verify"])
        try:
            provider = OSMVenueProvider.from_env()
        except ValueError:
            provider = None
        if provider is None:
            st.info(loc["unavailable"])
        elif city.strip() and country.strip():
            area_key = (city.strip(), country.strip())
            if st.button(loc["search"]):
                st.session_state.pop("local_areas", None)
                st.session_state.pop("local_venues", None)
                try:
                    with st.spinner(loc["search"]):
                        areas = provider.find_areas(*area_key)
                    st.session_state.local_areas = (area_key, areas)
                    if not areas:
                        st.info(loc["empty_area"])
                except Exception:
                    st.warning(loc["failed"])
            cached_areas = st.session_state.get("local_areas")
            if cached_areas and cached_areas[0] == area_key and cached_areas[1]:
                areas = cached_areas[1]
                area = st.selectbox(loc["choose_area"], areas, format_func=lambda a: a.label)
                radius = st.slider(loc["radius"], 1, 30, 10)
                venue_key = (area_key, area, st.session_state.selected_theme, radius)
                if st.button(loc["venues"]):
                    st.session_state.pop("local_venues", None)
                    try:
                        with st.spinner(loc["venues"]):
                            venues = provider.find_venues(area, st.session_state.selected_theme, radius)
                        st.session_state.local_venues = (venue_key, venues)
                        if not venues:
                            st.info(loc["empty_venues"])
                    except Exception:
                        st.warning(loc["failed"])
                cached_venues = st.session_state.get("local_venues")
                if cached_venues and cached_venues[0] == venue_key and cached_venues[1]:
                    chosen = st.selectbox(loc["choose_venue"], [None, *cached_venues[1]],
                                          format_func=lambda v: loc["no_venue"] if v is None else v.name)
                    st.caption("© OpenStreetMap contributors — https://www.openstreetmap.org/copyright")
                    st.caption(loc["verify"])
                    if chosen is not None:
                        selected_venue = chosen.context()
                        st.text(chosen.name)
                        st.caption(f'{loc["source"]}: {chosen.source_url}')
        else:
            st.caption(loc["missing"])

if planning_mode == "project":
    render_project_ui(language=language, theme=get_theme_label(st.session_state.selected_theme, language),
                      city=city, country=country, audience=audience, education_stage=education_stage,
                      activity_type=activity_type, venue=selected_venue)
    st.stop()

st.subheader(loc["context"])
left_col, right_col = st.columns(2)
with left_col:
    school_name = st.text_input(t["school_name"])
    goal = st.text_area(t["goal"], placeholder=t["goal_placeholder"], help=loc["goal_help"], max_chars=2000)
    subject_area = st.text_input(t["subject_area"])
    duration = st.slider(t["duration"], min_value=15, max_value=180, value=60, step=15)

with right_col:
    teacher_name = st.text_input(t["teacher_name"])
    emergency_contact = st.text_input(t["emergency_contact"])
    meeting_time = st.text_input(t["meeting_time_optional"])

st.markdown(f"### {t.get('transport_section', 'Transporte')}")

transport_mode = st.selectbox(
    t.get("transport_type", "Tipo de transporte"),
    options=[
        t.get("transport_none", "Sem transporte"),
        t.get("transport_private_bus", "Autocarro alugado"),
        t.get("transport_public", "Transporte público"),
        t.get("transport_other", "Outro"),
    ],
)

departure_time = ""
return_time = ""
public_transport_type = ""

transport_col1, transport_col2 = st.columns(2)

if transport_mode == t.get("transport_private_bus", "Autocarro alugado"):
    with transport_col1:
        departure_time = st.text_input(
            t.get("bus_departure_time_optional", "Hora indicativa de partida")
        )
    with transport_col2:
        return_time = st.text_input(
            t.get("estimated_return_time_optional", "Hora prevista / opcional de chegada")
        )

elif transport_mode == t.get("transport_public", "Transporte público"):
    public_transport_type = st.selectbox(
        t.get("public_transport_mode", "Meio de transporte público"),
        options=[
            t.get("public_transport_bus", "Autocarro"),
            t.get("public_transport_train", "Comboio"),
            t.get("public_transport_metro", "Metro"),
            t.get("public_transport_other", "Outro"),
        ],
    )

st.markdown(f"### {t.get('materials_and_participants', 'Materiais e participantes')}")

materials_needed = st.text_area(
    t.get("known_materials", "Observações logísticas / materiais já conhecidos")
)

student_materials = st.text_area(
    t.get("student_materials", "Materiais a trazer pelos alunos")
)

st.markdown(f"### {t.get('costs_and_participants', 'Custos e participantes')}")

cost_col1, cost_col2, cost_col3 = st.columns(3)

with cost_col1:
    student_count = st.number_input(
        t.get("student_count", "Número de alunos"),
        min_value=0,
        value=25,
        step=1,
    )

with cost_col2:
    price_per_student = st.number_input(
        t.get("price_per_student", "Valor por aluno (€)"),
        min_value=0.0,
        value=0.0,
        step=0.5,
    )

with cost_col3:
    total_cost = float(calculate_cost(student_count, price_per_student))
    st.metric(t.get("total_cost", "Custo total (€)"), f"{total_cost:.2f}")

suggested_subjects = suggest_subjects(st.session_state.selected_theme, st.session_state.language)
if suggested_subjects:
    st.markdown(f"### {t.get('suggested_subjects', 'Disciplinas sugeridas')}")
    st.markdown(", ".join(suggested_subjects))

include_image = st.checkbox(notice[1], value=False)
if st.button(t.get("generate", "Gerar plano"), use_container_width=True):
    st.session_state.result = None
    if bool(city.strip()) != bool(country.strip()):
        st.error(loc["missing"])
    elif not audience.strip():
        st.error(t["error_missing_audience"])
    else:
        with st.spinner(t["progress_generating"]):
            try:
                lang = st.session_state.language
                theme_label = get_theme_label(st.session_state.selected_theme, lang)
                transport_description = public_transport_type or transport_mode
                structured = generate_structured_plan(
                    theme=theme_label, goal=goal, audience=audience, duration=duration,
                    language=lang, activity_type=activity_type, subject_area=subject_area,
                    materials_needed=materials_needed, student_materials=student_materials,
                    student_count=student_count, transport_mode=transport_description,
                    city=city, country=country, education_stage=education_stage, venue=selected_venue,
                )
                plan_text = render_plan(structured, lang)
                if city.strip():
                    plan_text = f'## {loc["area"]}\n{city.strip()}, {country.strip()} — {education_stage}\n\n' + plan_text
                if selected_venue:
                    attribution = "\n© OpenStreetMap contributors — https://www.openstreetmap.org/copyright" if selected_venue["source_url"].startswith("https://www.openstreetmap.org/") else ""
                    plan_text += f'\n\n## {loc["source"]}\n{selected_venue["name"]}\n{selected_venue["source_url"]}{attribution}\n{loc["verify"]}'
                export = {"plan": structured, "learning_context": {"city": city.strip(), "country": country.strip(),
                          "education_stage": education_stage, "age_or_grade": audience,
                          "venue": selected_venue, "venue_verification_required": bool(selected_venue)}}
                banner = None
                if include_image:
                    try:
                        banner = generate_activity_image(theme_label)
                    except Exception:
                        st.warning(notice[3])
                paa = generate_paa_pdf(
                    school_name=school_name, activity_type=activity_type, theme=theme_label,
                    subject_area=subject_area, audience=audience, duration=duration,
                    plan_text=plan_text, total_cost=total_cost, banner_path=banner, language=lang,
                )
                is_classroom = activity_type == t["activity_type_classroom"]
                if is_classroom:
                    parents = generate_parents_materials_pdf(
                        school_name=school_name, teacher_name=teacher_name, theme=theme_label,
                        audience=audience, student_materials=student_materials, meeting_time=meeting_time,
                        emergency_contact=emergency_contact, banner_path=banner, language=lang,
                    )
                else:
                    parents = generate_parents_authorization_pdf(
                        school_name=school_name, theme=theme_label, audience=audience, meeting_time=meeting_time,
                        transport_mode=transport_description, departure_time=departure_time,
                        return_time=return_time, price_per_student=price_per_student,
                        emergency_contact=emergency_contact, banner_path=banner, language=lang,
                    )
                st.session_state.result = {
                    "language": lang, "plan": plan_text, "structured": export,
                    "banner": banner, "paa": paa, "parents": parents, "is_classroom": is_classroom,
                }
            except Exception:
                st.error(notice[2])

result = st.session_state.result
if result:
    rt = get_text(result["language"])
    st.caption(notice[4])
    if result["banner"]:
        st.image(result["banner"], width=560)
    render_plan_block(result["plan"], rt)
    pdf_col1, pdf_col2 = st.columns(2)
    with pdf_col1:
        st.download_button(rt["download_paa_pdf"], result["paa"], rt["paa_file"], "application/pdf", use_container_width=True)
    with pdf_col2:
        label = "download_parents_materials_pdf" if result["is_classroom"] else "download_parents_authorization_pdf"
        filename = "parents_materials_file" if result["is_classroom"] else "parents_authorization_file"
        st.download_button(rt[label], result["parents"], rt[filename], "application/pdf", use_container_width=True)
    st.download_button(notice[5], json.dumps(result["structured"], ensure_ascii=False, indent=2), "educational_plan.json", "application/json")
