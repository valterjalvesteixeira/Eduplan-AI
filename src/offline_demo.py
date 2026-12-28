"""Fixed fictional/demo data. Never calls a model or creates a review receipt."""
from src.project_planner import build_project_context
from src.pdf_generator import _build_pdf

LABELS={
    "en":("Offline demo (no API)","DEMONSTRATION ONLY — NOT AI-REVIEWED — NOT FOR CLASSROOM USE",
          "Choose an example","London biodiversity","Inclusive fictional city","Work mode","Individual","Group",
          "Species assignment","Each work unit","Across the class","Sessions","Teaching minutes","Work units",
          "Session","Minutes","Task","Research sources","Research list","Assignment","Work unit","Species slots",
          "Simulated delivery","Completed sessions","Minutes delivered","Completion","Download sample PDF",
          "This is a fixed example, not AI generation. No model or reviewer is called; live exports remain protected.",
          "Sample evaluation rubric","Sample student worksheet","Sample teacher preparation"),
    "pt":("Demonstração offline (sem API)","APENAS DEMONSTRAÇÃO — SEM REVISÃO IA — NÃO UTILIZAR EM AULA",
          "Selecionar exemplo","Biodiversidade de Londres","Cidade fictícia inclusiva","Modalidade","Individual","Grupo",
          "Distribuição de espécies","Por unidade de trabalho","Pela turma","Aulas","Minutos de aula","Unidades de trabalho",
          "Aula","Minutos","Tarefa","Fontes de investigação","Lista de pesquisa","Distribuição","Unidade de trabalho","Espécies atribuídas",
          "Simulação de execução","Aulas concluídas","Minutos lecionados","Conclusão","Descarregar PDF de exemplo",
          "Exemplo fixo, sem geração por IA. Nenhum modelo ou revisor é chamado; as exportações reais continuam protegidas.",
          "Exemplo de grelha de avaliação","Exemplo de ficha do aluno","Exemplo de preparação do professor"),
}
MODE_LABELS={"en":LABELS["en"][0],"pt":LABELS["pt"][0],"es":"Demostración sin API (ejemplo en inglés)","fr":"Démonstration sans API (exemple en anglais)"}
TASKS={
    "en":{
        "nature":["Distinguish native status from observed presence. Allocate research slots.",
                  "Use teacher-provided institutional extracts to compare species evidence.",
                  "Organise findings, distinguish evidence from inference, and prepare a poster.",
                  "Complete poster, rehearse and share findings with respectful feedback."],
        "city":["Identify accessibility needs through fictional scenarios.",
                "Sketch two fictional designs and compare shared-space trade-offs.",
                "Combine ideas into a model or diagram, taking different perspectives into account.",
                "Rehearse, present the design and invite constructive peer feedback."]},
    "pt":{
        "nature":["Distinguir estatuto nativo de presença observada. Distribuir a pesquisa.",
                  "Usar excertos institucionais fornecidos pelo professor para comparar evidências.",
                  "Organizar resultados, distinguir evidências de inferências e preparar um cartaz.",
                  "Concluir o cartaz, ensaiar e apresentar com feedback respeitador."],
        "city":["Identificar necessidades de acessibilidade através de cenários fictícios.",
                "Esboçar dois desenhos fictícios e comparar opções para os espaços comuns.",
                "Combinar ideias numa maquete ou desenho, considerando diferentes perspetivas.",
                "Ensaiar, apresentar o desenho e convidar os colegas a dar feedback construtivo."]},
}
WORKSHEETS={
    "en":{"nature":"For each research slot: name, evidence of native status, habitat, ecological role, threats, institutional source.",
          "city":"What could make the fictional space more accessible? Explain two design choices, consider a different perspective and suggest an improvement."},
    "pt":{"nature":"Por espécie: nome, evidência de estatuto nativo, habitat, função ecológica, ameaças e fonte institucional.",
          "city":"O que tornaria o espaço fictício mais acessível? Explica duas escolhas, considera outra perspetiva e propõe uma melhoria."}
}
PREP={"en":"Paper, pencils, teacher-reviewed printed evidence if applicable. Teacher supervision; no outside contact or personal disclosures.",
      "pt":"Papel, lápis e excertos institucionais revistos pelo professor, quando aplicável. Supervisão do professor; sem contactos externos nem revelações pessoais."}
RUBRIC={"en":"Evidence/reasoning 40%; product quality 30%; communication 20%; observable contribution 10%.",
        "pt":"Evidência/raciocínio 40%; qualidade do trabalho 30%; comunicação 20%; contributo observável 10%."}

def demo_project(topic="nature",language="pt",work_mode="group",scope="per_unit"):
    if topic not in ("nature","city") or language not in LABELS:
        raise ValueError("Unsupported demo")
    h=LABELS[language]
    nature=topic=="nature"
    context=build_project_context(theme="Environment" if nature else "Arts",goal=h[3 if nature else 4],
                                  audience="11–13",duration=90,language=language,student_count=25,
                                  sessions=4,work_mode=work_mode,group_size=4,species_count=10 if nature else 0,
                                  species_scope=scope,city="London" if nature else "",country="United Kingdom" if nature else "")
    return {"demo_only":True,"ai_reviewed":False,"title":h[3 if nature else 4],"topic":topic,
            "language":language,"context":context,"sessions":[{"session":i+1,"minutes":90,"task":task} for i,task in enumerate(TASKS[language][topic])],
            "worksheet":WORKSHEETS[language][topic],"preparation":PREP[language],"rubric":RUBRIC[language]}

def sample_pdf(demo):
    # Rebuild from fixed inputs; never accept arbitrary unreviewed content passed by a caller.
    fixed=demo_project(demo["topic"],demo["language"],demo["context"]["work_mode"],demo["context"]["species_scope"])
    h=LABELS[fixed["language"]]
    sections=[(h[1],h[27]),(h[2],fixed["title"]),
              (h[11],"\n".join(f"{h[14]} {row['session']} — {row['minutes']} min: {row['task']}" for row in fixed["sessions"])),
              (h[30],fixed["preparation"]),(h[29],fixed["worksheet"]),(h[28],fixed["rubric"])]
    if fixed["context"]["species"]:
        sections.append((h[18],"\n".join(f"{x['common_name_en']} ({x['scientific_name']})" for x in fixed["context"]["species"])))
        sections.append((h[17],"\n".join(x["url"] for x in fixed["context"]["approved_evidence"])))
    return _build_pdf(h[1],sections,watermark="DEMO — NOT AI REVIEWED")

def simulated_delivery(demo,completed):
    if type(completed) is not int or not 0<=completed<=4:
        raise ValueError("Invalid completed sessions")
    return {"demo_only":True,"sessions_completed":completed,"minutes_delivered":completed*90,"completion_pct":completed*25}
