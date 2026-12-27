"""Deterministic, privacy-minimising reporting (no AI calls or persistence)."""
import csv
import io
import math
from src.review_agent import require_reviewed
from src.pdf_generator import _build_pdf

OUTCOMES = ("released", "blocked", "error")
MODES = ("activity", "project")

def empty_metrics():
    return {mode: {"released":0,"blocked":0,"error":0,"elapsed_seconds":0.0} for mode in MODES}

def record_attempt(metrics, mode, outcome, elapsed_seconds):
    if mode not in MODES or outcome not in OUTCOMES or type(elapsed_seconds) not in (int,float) or not math.isfinite(elapsed_seconds) or elapsed_seconds < 0:
        raise ValueError("Invalid attempt metric")
    # Only counters and summed time; no event logs, identities, locations or free text.
    result = {key:dict(metrics[key]) for key in MODES}
    result[mode][outcome] += 1
    result[mode]["elapsed_seconds"] += elapsed_seconds
    return result

def operation_rows(metrics):
    rows = []
    for mode in MODES:
        m = metrics[mode]
        total = sum(m[k] for k in OUTCOMES)
        rows.append({"mode":mode,"attempts":total, **{k:m[k] for k in OUTCOMES},
                     "release_rate_pct":round(100*m["released"]/total,1) if total else None,
                     "mean_elapsed_seconds":round(m["elapsed_seconds"]/total,2) if total else None})
    return rows

def project_report(result, actual=None):
    """Report only a reviewed plan. Actuals are explicit teacher-entered class totals."""
    require_reviewed(result)
    c,p = result["context"],result["plan"]
    project = "sessions" in c
    n = c.get("sessions",1)
    planned_minutes = c["duration_minutes"]*n
    units = len(c["group_sizes"]) if project else None
    objectives = len(p["objectives"])
    rows = [{"session":i,"minutes":c["duration_minutes"]} for i in range(1,n+1)]
    report = {"kind":"project" if project else "activity",
              "planned_sessions":n,"planned_minutes":planned_minutes,"planned_students":c["student_count"],
              "planned_work_units":units,"planned_objectives":objectives,
              "approved_sources_available":len(c["approved_evidence"]),
              "approved_sources_used":len(result["policy"]["used_evidence_ids"]),
              "automated_checks_passed":len(result["policy"]["checks"]),
              "teacher_review_required":True,"sessions":rows,"actual":None}
    if project:
        report["presentation_minutes"] = c["presentation_minutes"]
        report["rubric_weights_total"] = sum(row["weight"] for row in p["rubric"])
    if actual is not None:
        required = {"sessions_completed","minutes_delivered","objectives_addressed"}
        if project: required.add("work_units_submitted")
        if not isinstance(actual,dict) or set(actual)!=required or any(type(v) is not int or v<0 for v in actual.values()):
            raise ValueError("Invalid aggregate reporting values")
        if actual["sessions_completed"]>n or actual["objectives_addressed"]>objectives or actual["minutes_delivered"]>10080:
            raise ValueError("Actual count exceeds reporting bounds")
        if project and actual["work_units_submitted"]>units:
            raise ValueError("Submitted work units exceed planned work units")
        if actual["minutes_delivered"]==0 and any(v>0 for k,v in actual.items() if k!="minutes_delivered"):
            raise ValueError("Delivery activity requires actual teaching time")
        report["actual"] = dict(actual,session_completion_pct=round(100*actual["sessions_completed"]/n,1),
                                objective_coverage_pct=round(100*actual["objectives_addressed"]/objectives,1),
                                minutes_variance=actual["minutes_delivered"]-planned_minutes)
        if project:
            report["actual"]["work_submission_pct"] = round(100*actual["work_units_submitted"]/units,1)
    return report

LABELS = {
    "pt": {"report":"Relatório pedagógico","mode":"Modalidade","activity":"Atividade","project":"Projeto","planned_sessions":"Aulas previstas","planned_minutes":"Minutos previstos","planned_students":"Alunos previstos","planned_work_units":"Unidades de trabalho previstas","planned_objectives":"Objetivos previstos","approved_sources_available":"Fontes autorizadas disponíveis","approved_sources_used":"Fontes autorizadas utilizadas (indicadas pelo revisor)","automated_checks_passed":"Verificações automatizadas aprovadas","presentation_minutes":"Minutos de apresentação","rubric_weights_total":"Total da ponderação (%)","actual":"Execução — valores indicados pelo professor","sessions_completed":"Aulas concluídas","minutes_delivered":"Minutos lecionados","objectives_addressed":"Objetivos abordados","work_units_submitted":"Trabalhos entregues","session_completion_pct":"Execução das aulas (%)","objective_coverage_pct":"Cobertura dos objetivos (%)","minutes_variance":"Desvio de minutos","work_submission_pct":"Entrega de trabalhos (%)","notice":"Planeamento e execução são distintos. Os indicadores não medem a aprendizagem, a personalidade ou a empatia dos alunos. A revisão do professor é necessária.","unmeasured":"Execução ainda não registada."},
    "en": {"report":"Educational report","mode":"Mode","activity":"Activity","project":"Project","planned_sessions":"Planned sessions","planned_minutes":"Planned minutes","planned_students":"Planned students","planned_work_units":"Planned work units","planned_objectives":"Planned objectives","approved_sources_available":"Approved sources available","approved_sources_used":"Approved sources used (reviewer reported)","automated_checks_passed":"Automated checks passed","presentation_minutes":"Presentation minutes","rubric_weights_total":"Rubric weight total (%)","actual":"Delivery — teacher-reported totals","sessions_completed":"Sessions completed","minutes_delivered":"Minutes delivered","objectives_addressed":"Objectives addressed","work_units_submitted":"Work units submitted","session_completion_pct":"Session completion (%)","objective_coverage_pct":"Objective coverage (%)","minutes_variance":"Minutes variance","work_submission_pct":"Work submission (%)","notice":"Planning and delivery are distinct. These indicators do not measure pupils’ learning, personality or empathy. Teacher review is required.","unmeasured":"Delivery not yet recorded."},
    "es": {"report":"Informe pedagógico","mode":"Modalidad","activity":"Actividad","project":"Proyecto","planned_sessions":"Sesiones previstas","planned_minutes":"Minutos previstos","planned_students":"Alumnos previstos","planned_work_units":"Unidades de trabajo previstas","planned_objectives":"Objetivos previstos","approved_sources_available":"Fuentes autorizadas disponibles","approved_sources_used":"Fuentes autorizadas utilizadas (según revisor)","automated_checks_passed":"Comprobaciones superadas","presentation_minutes":"Minutos de presentación","rubric_weights_total":"Ponderación total (%)","actual":"Ejecución — datos del docente","sessions_completed":"Sesiones completadas","minutes_delivered":"Minutos impartidos","objectives_addressed":"Objetivos abordados","work_units_submitted":"Trabajos entregados","session_completion_pct":"Sesiones completadas (%)","objective_coverage_pct":"Cobertura de objetivos (%)","minutes_variance":"Desviación de minutos","work_submission_pct":"Entrega de trabajos (%)","notice":"Planificación y ejecución son distintas. Los indicadores no miden el aprendizaje, personalidad ni empatía. Se requiere revisión docente.","unmeasured":"Ejecución sin registrar."},
    "fr": {"report":"Rapport pédagogique","mode":"Mode","activity":"Activité","project":"Projet","planned_sessions":"Séances prévues","planned_minutes":"Minutes prévues","planned_students":"Élèves prévus","planned_work_units":"Unités de travail prévues","planned_objectives":"Objectifs prévus","approved_sources_available":"Sources autorisées disponibles","approved_sources_used":"Sources autorisées utilisées (selon relecteur)","automated_checks_passed":"Contrôles réussis","presentation_minutes":"Minutes de présentation","rubric_weights_total":"Pondération totale (%)","actual":"Réalisation — données de l’enseignant","sessions_completed":"Séances terminées","minutes_delivered":"Minutes dispensées","objectives_addressed":"Objectifs abordés","work_units_submitted":"Travaux remis","session_completion_pct":"Séances terminées (%)","objective_coverage_pct":"Objectifs abordés (%)","minutes_variance":"Écart en minutes","work_submission_pct":"Travaux remis (%)","notice":"La planification et la réalisation sont distinctes. Les indicateurs ne mesurent ni l’apprentissage, ni la personnalité, ni l’empathie. Validation enseignante requise.","unmeasured":"Réalisation non enregistrée."},
}

def report_rows(report, language):
    h = LABELS[language]
    plan = [{"section":h["report"],"indicator":h[k],"value":v} for k,v in report.items()
            if k in h and k!="actual" and v is not None]
    actual = [{"section":h["actual"],"indicator":h[k],"value":v} for k,v in (report["actual"] or {}).items()]
    return plan+actual

def csv_bytes(rows):
    if not rows: raise ValueError("No rows")
    output=io.StringIO(newline="")
    writer=csv.DictWriter(output,fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8-sig")

def report_pdf(report, language):
    h=LABELS[language]
    rows=report_rows(report,language)
    sections=[]
    for section in (h["report"],h["actual"]):
        body="\n".join(f"{r['indicator']}: {r['value']}" for r in rows if r["section"]==section)
        sections.append((section,body or h["unmeasured"]))
    sections.append((h["report"],h["notice"]))
    return _build_pdf(h["report"],sections)
