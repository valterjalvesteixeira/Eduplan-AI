import streamlit as st
from src.offline_demo import LABELS, demo_project, sample_pdf, simulated_delivery

def show_offline_demo(language):
    # Spanish/French demo labels explicitly indicate English sample.
    language=language if language in LABELS else "en"
    h=LABELS[language]
    st.subheader(h[0])
    st.warning(h[1])
    st.caption(h[27])
    topic=st.selectbox(h[2],["nature","city"],format_func=lambda x:h[3 if x=="nature" else 4],key="demo_topic")
    mode=st.radio(h[5],["individual","group"],format_func=lambda x:h[6 if x=="individual" else 7],key="demo_mode")
    scope="per_unit"
    if topic=="nature":
        scope=st.radio(h[8],["per_unit","whole_class"],format_func=lambda x:h[9 if x=="per_unit" else 10],key="demo_scope")
    demo=demo_project(topic,language,mode,scope)
    c=demo["context"]
    st.header(demo["title"])
    a,b,d=st.columns(3)
    a.metric(h[11],c["sessions"])
    b.metric(h[12],c["total_minutes"])
    d.metric(h[13],len(c["group_sizes"]))
    st.table([{h[14]:r["session"],h[15]:r["minutes"],h[16]:r["task"]} for r in demo["sessions"]])
    st.markdown(f"**{h[30]}**")
    st.text(demo["preparation"])
    st.markdown(f"**{h[29]}**")
    st.text(demo["worksheet"])
    st.markdown(f"**{h[28]}**")
    st.text(demo["rubric"])
    if c["species"]:
        st.subheader(h[18])
        st.table(c["species"])
        st.caption("Native or probably native in Richmond; not a confirmed observation." if language=="en" else "Nativas ou provavelmente nativas em Richmond; não confirma observação local.")
        st.subheader(h[17])
        for item in c["approved_evidence"]:
            st.markdown(f"[{item['institution']}]({item['url']})")
        with st.expander(h[19]):
            st.table([{h[20]:row["unit"],h[21]:", ".join(map(str,row["species_slots"]))} for row in c["assignments"]])
    st.subheader(h[22])
    complete=st.slider(h[23],0,4,0,key="demo_completed")
    simulated=simulated_delivery(demo,complete)
    a,b=st.columns(2)
    a.metric(h[24],simulated["minutes_delivered"])
    b.metric(h[25],f"{simulated['completion_pct']}%")
    st.download_button(h[26],sample_pdf(demo),"eduplan_DEMO_not_reviewed.pdf","application/pdf",key="demo_pdf")
