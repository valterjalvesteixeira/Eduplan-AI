"""Session-local reporting UI; no external telemetry or user/student identifiers."""
import streamlit as st
from src.reporting import (empty_metrics, record_attempt, operation_rows, project_report,
                           report_rows, csv_bytes, report_pdf, LABELS)

UI = {
 "en":("Reports and analytics","Operational analytics — this browser session","Attempts","Released","Blocked by review","Other errors","Mean duration (s)","Download operational CSV","Record delivery totals","Download educational report (PDF)","Download educational report (CSV)","No central storage. Counters reset when the session ends. Release rate is not a quality score.","Clear session counters"),
 "pt":("Relatórios e análise","Análise operacional — sessão deste navegador","Tentativas","Disponibilizados","Bloqueados pela revisão","Outros erros","Tempo médio (s)","Descarregar CSV operacional","Registar execução da atividade","Descarregar relatório pedagógico (PDF)","Descarregar relatório pedagógico (CSV)","Sem armazenamento central. Os contadores são reiniciados no fim da sessão. A taxa de disponibilização não é uma medida de qualidade.","Limpar contadores da sessão"),
 "es":("Informes y análisis","Análisis operativo — sesión del navegador","Intentos","Entregados","Bloqueados por revisión","Otros errores","Tiempo medio (s)","Descargar CSV operativo","Registrar ejecución","Descargar informe pedagógico (PDF)","Descargar informe pedagógico (CSV)","Sin almacenamiento central. Los contadores se reinician al finalizar la sesión. La tasa de entrega no mide calidad.","Borrar contadores"),
 "fr":("Rapports et analyse","Analyse opérationnelle — session navigateur","Tentatives","Remis","Bloqués par contrôle","Autres erreurs","Durée moyenne (s)","Télécharger le CSV opérationnel","Enregistrer la réalisation","Télécharger le rapport pédagogique (PDF)","Télécharger le rapport pédagogique (CSV)","Pas de stockage central. Les compteurs sont réinitialisés en fin de session. Le taux de remise ne mesure pas la qualité.","Effacer les compteurs"),
}

def record_ui_attempt(mode,outcome,elapsed):
    st.session_state.eduplan_metrics=record_attempt(st.session_state.get("eduplan_metrics",empty_metrics()),mode,outcome,elapsed)

def show_operations(language):
    u=UI[language]; h=LABELS[language]
    st.subheader(u[1])
    rows=operation_rows(st.session_state.get("eduplan_metrics",empty_metrics()))
    for row in rows:
        st.markdown(f"**{h[row['mode']]}**")
        cols=st.columns(5)
        for col,label,key in zip(cols,u[2:7],("attempts","released","blocked","error","mean_elapsed_seconds")):
            col.metric(label,row[key] if row[key] is not None else "—")
    st.caption(u[11])
    st.download_button(u[7],csv_bytes(rows),"eduplan_operations.csv","text/csv",key="operations_download")
    if st.button(u[12],key="clear_operation_metrics"):
        st.session_state.eduplan_metrics=empty_metrics()
        st.rerun()

def show_educational_report(result,language):
    h=LABELS[language];u=UI[language]
    report=project_report(result)
    with st.expander(h["report"],expanded=False):
        a,b,c=st.columns(3)
        a.metric(h["planned_sessions"],report["planned_sessions"])
        b.metric(h["planned_minutes"],report["planned_minutes"])
        c.metric(h["automated_checks_passed"],report["automated_checks_passed"])
        st.table([{"indicator":r["indicator"],"value":r["value"]} for r in report_rows(report,language)])
        # Unique per reviewed content, so actuals never carry over to another project.
        key=result["policy"]["content_sha256"]
        if st.checkbox(u[8],key=f"actual_{key}"):
            actual={}
            for field,limit in (("sessions_completed",report["planned_sessions"]),("minutes_delivered",10080),
                                ("objectives_addressed",report["planned_objectives"])):
                actual[field]=st.number_input(h[field],0,limit,0,key=f"{field}_{key}")
            if report["kind"]=="project":
                actual["work_units_submitted"]=st.number_input(h["work_units_submitted"],0,report["planned_work_units"],0,key=f"submitted_{key}")
            try:
                report=project_report(result,actual)
            except ValueError:
                st.warning(h["unmeasured"])
            if report["actual"] is not None:
                st.table([{"indicator":h[k],"value":v} for k,v in report["actual"].items()])
        else:
            st.caption(h["unmeasured"])
        st.caption(h["notice"])
        st.download_button(u[9],report_pdf(report,language),"eduplan_educational_report.pdf","application/pdf",key=f"report_pdf_{key}")
        st.download_button(u[10],csv_bytes(report_rows(report,language)),"eduplan_educational_report.csv","text/csv",key=f"report_csv_{key}")
