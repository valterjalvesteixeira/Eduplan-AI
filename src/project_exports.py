"""Teacher guide and student workbook with deterministic timing and research slots."""
from src.review_agent import require_reviewed
from src.pdf_generator import _build_pdf
from src.education_policy import DRAFT_NOTICE, social_section, evidence_section

LABELS = {
    "en": ("Teacher guide", "Student workbook", "Overview", "Objectives", "Materials", "Team / individual tasks", "Session", "Evidence", "Worksheet", "Final presentation", "Presentation / deliverable", "Assessment rubric", "Adaptations", "Teacher checks", "Research pack", "Assignments", "Native status and local evidence", "Habitat, ecological role and threats", "Source and date", "Scientific name", "Project brief", "group / individual", "Parallel gallery: simultaneous displays and peer feedback.", "Sequential presentations: share time equally.", "Unverified research slot", "Native or probably native in Richmond; common London woodland taxa. Trees and shrubs only. Not a confirmed sighting.", "No vetted local list for this selection. Verify names and native status before use."),
    "pt": ("Guia do professor", "Caderno do aluno", "Enquadramento", "Objetivos", "Materiais", "Tarefas de grupo / individuais", "Aula", "Evidência", "Ficha de trabalho", "Apresentação final", "Apresentação / trabalho final", "Grelha de avaliação", "Adaptações", "Verificações", "Dossiê de pesquisa", "Distribuição", "Estatuto nativo e evidência local", "Habitat, função ecológica e ameaças", "Fonte e data", "Nome científico", "Enunciado", "grupo / individual", "Galeria em paralelo: apresentações simultâneas e feedback entre pares.", "Apresentações sequenciais: dividir o tempo igualmente.", "Espécie por verificar", "Nativas ou provavelmente nativas em Richmond; comuns nos bosques de Londres. Apenas árvores e arbustos. Não confirma observação local.", "Sem lista local validada para esta seleção. Verificar nomes e estatuto nativo antes de utilizar."),
    "es": ("Guía docente", "Cuaderno del alumno", "Contexto", "Objetivos", "Materiales", "Tareas individuales / grupales", "Sesión", "Evidencia", "Ficha", "Presentación final", "Presentación / entrega", "Rúbrica", "Adaptaciones", "Verificaciones", "Investigación", "Distribución", "Origen nativo y evidencia local", "Hábitat, función ecológica y amenazas", "Fuente y fecha", "Nombre científico", "Enunciado", "grupo / individual", "Galería simultánea con comentarios entre compañeros.", "Presentaciones sucesivas: reparto equitativo del tiempo.", "Especie por verificar", "Nativas o probablemente nativas de Richmond; comunes en bosques de Londres. Solo árboles y arbustos. No confirma avistamientos.", "Sin lista local validada. Verificar nombres y origen nativo antes de usar."),
    "fr": ("Guide enseignant", "Cahier élève", "Contexte", "Objectifs", "Matériel", "Tâches individuelles / collectives", "Séance", "Preuve", "Fiche", "Présentation finale", "Présentation / rendu", "Grille d’évaluation", "Adaptations", "Vérifications", "Dossier de recherche", "Répartition", "Statut indigène et preuve locale", "Habitat, rôle écologique et menaces", "Source et date", "Nom scientifique", "Consigne", "groupe / individuel", "Galerie simultanée et retours entre pairs.", "Présentations successives : partager le temps.", "Espèce à vérifier", "Indigènes ou probablement indigènes à Richmond ; courantes dans les bois londoniens. Arbres et arbustes uniquement. Aucune observation confirmée.", "Pas de liste locale validée. Vérifier les noms et le statut indigène avant utilisation."),
}

def project_sections(result, language, student=False):
    require_reviewed(result)
    p, c = result["plan"], result["context"]
    h = LABELS[language]
    bullets = lambda values: "\n".join("• " + val for val in values)
    sections = [(h[13], DRAFT_NOTICE[language]), (h[20] if student else h[2], p["student_brief"] if student else p["overview"]),
                (h[3], bullets(p["objectives"])), (h[10], p["deliverable"]),
                (h[5], bullets(p["work_guidance"])),
                (h[4], bullets(p["student_materials"] if student else p["teacher_materials"] + p["student_materials"]))]
    for i, lesson in enumerate(p["sessions"], 1):
        content = bullets(lesson["worksheet"]) if student else "\n".join(f"{step['minutes']} min — {step['activity']}" for step in lesson["steps"]) + "\n\n" + h[7] + ": " + lesson["evidence"] + "\n\n" + h[8] + ":\n" + bullets(lesson["worksheet"])
        if i == c["sessions"]:
            content += f"\n\n{h[9]} ({c['presentation_minutes']} min): " + h[22 if c["presentation_mode"] == "parallel_gallery" else 23]
        sections.append((f"{h[6]} {i}: {lesson['title']} ({c['duration_minutes']} min)", content))
    sections.extend([social_section(p, language), evidence_section(c["approved_evidence"], language)])
    if c["species_count"]:
        sections.append((h[14], h[25 if c["species"] else 26] + "\n" + "\n".join(c["species_sources"])))
        sections.append((h[15], "\n".join(f"{h[21]} {row['unit']}: " + ", ".join(map(str,row["species_slots"])) for row in c["assignments"])))
        for i in range(c["species_count"]):
            species = c["species"][i] if c["species"] else None
            name = f"{species['common_name_en']} ({species['scientific_name']})" if species else h[24]
            sections.append((f"{i+1}. {name}", f"{h[19]}: __________________\n{h[16]}: __________________\n\n{h[17]}: __________________\n\n{h[18]}: __________________"))
    sections.append((h[11], "\n\n".join(f"{r['criterion']} ({r['weight']}%)\n" + "\n".join(f"{i+1}/4: {level}" for i,level in enumerate(r["levels"])) for r in p["rubric"])))
    sections.append((h[12], bullets(p["adaptations"])))
    if not student:
        sections.append((h[13], bullets(p["verification"])))
    return sections

def project_pdf(result, language, student=False):
    heading = LABELS[language][int(student)]
    return _build_pdf(f"{heading}: {result['plan']['title']}", project_sections(result, language, student))

def render_project(result, language):
    return "\n\n".join(f"## {heading}\n{body}" for heading,body in project_sections(result,language))
