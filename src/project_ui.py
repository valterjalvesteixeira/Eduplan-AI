"""Project workflow, separate from the single-activity and administrative form."""
import json
from time import perf_counter
import streamlit as st
from src.project_planner import generate_project
from src.project_exports import project_pdf, render_project
from src.education_policy import DRAFT_NOTICE
from src.review_agent import ReviewBlocked, BLOCKED_MESSAGE, review_message
from src.reporting_ui import record_ui_attempt, show_educational_report

UI = {
    "en": ("Planning mode", "Single activity", "Multi-session project", "Project goal / topic", "Number of sessions", "Minutes per session", "Work mode", "Individual", "Group", "Target group size", "Class size", "Species research project", "Number of distinct species", "Species coverage", "Per student / group", "Across the class", "Generate project", "Download teacher guide (PDF)", "Download student workbook (PDF)", "Download project (JSON)", "Review the generated content and sources before teaching.", "Planning failed. Check inputs and API configuration. No material released.", "No verified catalog for some locations; research slots will remain unnamed.", "Total teaching time"),
    "pt": ("Modo de planeamento", "Atividade única", "Projeto de várias aulas", "Objetivo / tema do projeto", "Número de aulas", "Minutos por aula", "Modalidade", "Individual", "Grupo", "Dimensão pretendida do grupo", "Número de alunos", "Projeto de investigação de espécies", "Número de espécies distintas", "Cobertura de espécies", "Por aluno / grupo", "Pela turma", "Gerar projeto", "Descarregar guia do professor (PDF)", "Descarregar caderno do aluno (PDF)", "Descarregar projeto (JSON)", "Reveja o conteúdo e as fontes antes de lecionar.", "Falha na geração. Verifique os dados e configuração da API. Nenhum material foi disponibilizado.", "Sem catálogo validado para alguns locais; as espécies ficam por identificar.", "Tempo total de aulas"),
    "es": ("Modo de planificación", "Actividad única", "Proyecto de varias sesiones", "Objetivo / tema del proyecto", "Número de sesiones", "Minutos por sesión", "Modalidad", "Individual", "Grupo", "Tamaño del grupo", "Número de alumnos", "Proyecto de investigación de especies", "Número de especies distintas", "Cobertura de especies", "Por alumno / grupo", "Por clase", "Generar proyecto", "Descargar guía docente (PDF)", "Descargar cuaderno (PDF)", "Descargar proyecto (JSON)", "Revise el contenido y las fuentes antes de enseñar.", "Error de generación. Compruebe los datos y la API. No se ha entregado material.", "Sin catálogo validado para algunos lugares; las especies quedan por identificar.", "Tiempo total"),
    "fr": ("Mode de planification", "Activité unique", "Projet de plusieurs séances", "Objectif / thème du projet", "Nombre de séances", "Minutes par séance", "Modalité", "Individuel", "Groupe", "Taille du groupe", "Nombre d'élèves", "Projet de recherche d’espèces", "Nombre d’espèces distinctes", "Couverture des espèces", "Par élève / groupe", "Dans la classe", "Générer le projet", "Télécharger le guide (PDF)", "Télécharger le cahier (PDF)", "Télécharger le projet (JSON)", "Vérifiez le contenu et les sources avant le cours.", "Échec de génération. Vérifiez les données et l’API. Aucun matériel n’a été remis.", "Sans catalogue validé pour certains lieux, les espèces restent à identifier.", "Temps total"),
}

def render_project_ui(*, language, theme, city, country, audience, education_stage, activity_type, venue):
    u = UI[language]
    goal = st.text_area(u[3], max_chars=2000, key="project_goal")
    a,b = st.columns(2)
    sessions = a.number_input(u[4], min_value=1, max_value=8, value=4)
    duration = b.slider(u[5], 15, 180, 90, 15)
    st.metric(u[23], f"{sessions * duration} min")
    work_mode = st.radio(u[6], ["individual","group"], format_func=lambda v: u[7 if v=="individual" else 8], horizontal=True, key="project_work_mode")
    students = st.number_input(u[10], 1, 200, 25, key="project_students")
    group_size = st.number_input(u[9], 2, 12, 4, key="project_group_size") if work_mode == "group" else 4
    species_count = 0
    scope = "per_unit"
    if st.checkbox(u[11], key="project_species"):
        species_count = st.number_input(u[12], 1, 20, 10)
        scope = st.radio(u[13], ["per_unit","whole_class"], format_func=lambda v: u[14 if v=="per_unit" else 15])
        st.caption(u[22])
    if st.button(u[16], use_container_width=True):
        st.session_state.pop("project_result", None)
        st.session_state.pop("project_teacher_approved", None)
        started=perf_counter()
        try:
            with st.spinner(u[16]):
                result = generate_project(theme=theme, goal=goal, audience=audience, duration=duration,
                                          language=language, activity_type=activity_type, city=city, country=country,
                                          education_stage=education_stage, venue=venue, student_count=students,
                                          sessions=sessions, work_mode=work_mode, group_size=group_size,
                                          species_count=species_count, species_scope=scope)
                teacher = project_pdf(result, language)
                student = project_pdf(result, language, student=True)
                st.session_state.pop("project_teacher_approved", None)
                st.session_state.project_result = (result, language, teacher, student)
                record_ui_attempt("project","released",perf_counter()-started)
        except ReviewBlocked:
            record_ui_attempt("project","blocked",perf_counter()-started)
            st.error(BLOCKED_MESSAGE[language])
        except Exception:
            record_ui_attempt("project","error",perf_counter()-started)
            st.error(u[21])
    if st.session_state.get("project_result"):
        result, lang, teacher, student = st.session_state.project_result
        r = UI[lang]
        st.success(review_message(result, lang))
        st.warning(DRAFT_NOTICE[lang])
        st.markdown(render_project(result, lang))
        st.download_button(r[17], teacher, "eduplan_teacher_guide.pdf", "application/pdf")
        approved = st.checkbox({"en":"I reviewed the student material, safeguarding and approved evidence.",
                                "pt":"Revi o material dos alunos, a proteção e as fontes autorizadas.",
                                "es":"He revisado el material, la protección y las fuentes autorizadas.",
                                "fr":"J’ai vérifié le matériel, la protection des élèves et les sources autorisées."}[lang], key="project_teacher_approved")
        st.download_button(r[18], student, "eduplan_student_workbook.pdf", "application/pdf", disabled=not approved)
        st.download_button(r[19], json.dumps(result, ensure_ascii=False, indent=2), "eduplan_project.json", "application/json")

        show_educational_report(result, lang)
