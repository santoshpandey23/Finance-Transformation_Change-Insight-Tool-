
from __future__ import annotations
from pathlib import Path
import copy
import altair as alt
import pandas as pd
import streamlit as st

from utils.calculations import (
    IMPACT_DIMS, READINESS_DIMS, RISK_DIMS, DIMENSION_GUIDES, DEFAULT_EQUAL_WEIGHTS,
    ensure_master_schema, ensure_stakeholder_schema, get_dimension_tooltip,
    get_rating_descriptor, build_overview_text, generate_next_change_id,
)
from utils.export_utils import build_excel_export
from utils.session_manager import save_session, load_session, list_sessions
from utils.ui_helpers import apply_app_css, safe_df, show_validation_messages, metric_row, render_dimension_guide
from utils.validation import validate_master_df, validate_stakeholder_df, validate_weights

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / 'data'
SESSION_DIR = BASE_DIR / 'sessions'

st.set_page_config(page_title='Finance Change Impact Tool', layout='wide')
apply_app_css()


def _default_filters(master_df: pd.DataFrame) -> dict:
    towers = sorted(master_df['Tower'].dropna().unique().tolist())
    return {
        'selected_towers': towers,
        'scenario_levels': sorted(master_df['Scenario_Level'].dropna().unique().tolist()),
        'impact_metric': 'Impact_Score',
        'overall_min': 1.0,
        'selected_metric_min': 1.0,
    }


def load_baselines():
    master = ensure_master_schema(pd.read_csv(DATA_DIR / 'finance_change_impact_dataset.csv'), DEFAULT_EQUAL_WEIGHTS)
    stakeholder = ensure_stakeholder_schema(pd.read_csv(DATA_DIR / 'stakeholder_impact_dataset.csv'))
    return master, stakeholder

if 'baseline_master' not in st.session_state:
    bm, bs = load_baselines()
    st.session_state['baseline_master'] = bm.copy()
    st.session_state['baseline_stakeholder'] = bs.copy()
if 'weights' not in st.session_state:
    st.session_state['weights'] = copy.deepcopy(DEFAULT_EQUAL_WEIGHTS)
if 'master_df' not in st.session_state:
    st.session_state['master_df'] = ensure_master_schema(st.session_state['baseline_master'].copy(), st.session_state['weights'])
if 'stakeholder_df' not in st.session_state:
    st.session_state['stakeholder_df'] = ensure_stakeholder_schema(st.session_state['baseline_stakeholder'].copy())
if 'filters' not in st.session_state:
    st.session_state['filters'] = _default_filters(st.session_state['master_df'])


def sync_and_recalc():
    st.session_state['master_df'] = ensure_master_schema(st.session_state['master_df'], st.session_state['weights'])
    st.session_state['stakeholder_df'] = ensure_stakeholder_schema(st.session_state['stakeholder_df'])


sync_and_recalc()
master_df = st.session_state['master_df']
stakeholder_df = st.session_state['stakeholder_df']

# Sidebar
st.sidebar.title('Finance Change Impact Tool')
st.sidebar.markdown('<div class="small-note">MVP focused on robust change impact assessment.</div>', unsafe_allow_html=True)

st.sidebar.subheader('Weight configuration')
for group_name, dims, title in [('impact', IMPACT_DIMS, 'Impact weights'), ('readiness', READINESS_DIMS, 'Readiness weights'), ('risk', RISK_DIMS, 'Risk weights')]:
    with st.sidebar.expander(title, expanded=False):
        for dim in dims:
            label = DIMENSION_GUIDES[dim]['label']
            key = f'wt_{group_name}_{dim}'
            current = float(st.session_state['weights'][group_name].get(dim, 0))
            st.session_state['weights'][group_name][dim] = st.number_input(label, min_value=0.0, max_value=100.0, value=current, step=1.0, key=key)
        total = sum(st.session_state['weights'][group_name].values())
        st.caption(f'Total = {total:.2f}%')
        if st.button(f'Reset {title.lower()}', key=f'reset_{group_name}'):
            st.session_state['weights'][group_name] = copy.deepcopy(DEFAULT_EQUAL_WEIGHTS[group_name])
            st.rerun()

weight_issues = validate_weights(st.session_state['weights'])
if weight_issues:
    for msg in weight_issues:
        st.sidebar.warning(msg)
else:
    sync_and_recalc()

master_df = st.session_state['master_df']
stakeholder_df = st.session_state['stakeholder_df']

st.sidebar.markdown('---')
st.sidebar.subheader('Leadership filters')
all_towers = sorted(master_df['Tower'].dropna().unique().tolist())
all_levels = sorted(master_df['Scenario_Level'].dropna().unique().tolist())
filters = st.session_state['filters']
filters['selected_towers'] = st.sidebar.multiselect('Tower', all_towers, default=filters.get('selected_towers', all_towers))
filters['scenario_levels'] = st.sidebar.multiselect('Scenario level', all_levels, default=filters.get('scenario_levels', all_levels))
filters['impact_metric'] = st.sidebar.selectbox('Rank top changes by', ['Impact_Score','AI_Impact','Role_Change','Tech_Change','Control_Change','Risk_Score','Readiness_Score'], index=['Impact_Score','AI_Impact','Role_Change','Tech_Change','Control_Change','Risk_Score','Readiness_Score'].index(filters.get('impact_metric','Impact_Score')))
filters['overall_min'] = st.sidebar.slider('Minimum overall impact score', 1.0, 5.0, float(filters.get('overall_min',1.0)), 0.1)
filters['selected_metric_min'] = st.sidebar.slider('Minimum selected metric', 1.0, 5.0, float(filters.get('selected_metric_min',1.0)), 0.1)
st.session_state['filters'] = filters

st.sidebar.markdown('---')
st.sidebar.subheader('Session controls')
save_name = st.sidebar.text_input('Session name', value='mvp_session')
if st.sidebar.button('Save session'):
    path = save_session(SESSION_DIR, save_name, st.session_state['master_df'], st.session_state['stakeholder_df'], st.session_state['filters'], st.session_state['weights'])
    st.sidebar.success(f'Saved: {path.name}')
available_sessions = list_sessions(SESSION_DIR)
load_choice = st.sidebar.selectbox('Load session', [''] + available_sessions)
if st.sidebar.button('Load selected session') and load_choice:
    payload = load_session(SESSION_DIR, load_choice)
    st.session_state['weights'] = payload.get('weights', copy.deepcopy(DEFAULT_EQUAL_WEIGHTS))
    st.session_state['master_df'] = ensure_master_schema(pd.DataFrame(payload['master']), st.session_state['weights'])
    st.session_state['stakeholder_df'] = ensure_stakeholder_schema(pd.DataFrame(payload['stakeholder']))
    st.session_state['filters'] = payload.get('filters', _default_filters(st.session_state['master_df']))
    st.rerun()
if st.sidebar.button('Reset to baseline'):
    st.session_state['weights'] = copy.deepcopy(DEFAULT_EQUAL_WEIGHTS)
    st.session_state['master_df'] = ensure_master_schema(st.session_state['baseline_master'].copy(), st.session_state['weights'])
    st.session_state['stakeholder_df'] = ensure_stakeholder_schema(st.session_state['baseline_stakeholder'].copy())
    st.session_state['filters'] = _default_filters(st.session_state['master_df'])
    st.rerun()

sync_and_recalc()
master_df = st.session_state['master_df']
stakeholder_df = st.session_state['stakeholder_df']
filters = st.session_state['filters']
filtered_master = master_df[master_df['Tower'].isin(filters['selected_towers']) & master_df['Scenario_Level'].isin(filters['scenario_levels'])].copy()
filtered_master = filtered_master[filtered_master['Impact_Score'] >= float(filters['overall_min'])]
metric = filters['impact_metric']
filtered_master = filtered_master[filtered_master[metric] >= float(filters['selected_metric_min'])]
filtered_stakeholder = stakeholder_df[stakeholder_df['Change_ID'].isin(filtered_master['Change_ID'])].copy()

st.title('Finance Change Impact Tool')
st.caption('One shared dataset drives every tab. Changes made anywhere should sync everywhere.')
issues = validate_master_df(master_df) + validate_stakeholder_df(stakeholder_df, master_df['Change_ID']) + weight_issues
if issues:
    show_validation_messages(issues)


tabs = st.tabs(['Program Overview','Master Table','Impact Assessment','Readiness & Risk','Stakeholder View','Leadership Dashboard','Export & Save'])

with tabs[0]:
    st.subheader('Portfolio overview')
    st.write(build_overview_text(filtered_master))
    metric_row('Unique changes', filtered_master['Change_ID'].nunique(), 'Average impact', f"{filtered_master['Impact_Score'].mean():.2f}" if not filtered_master.empty else '0.00', 'Average risk', f"{filtered_master['Risk_Score'].mean():.2f}" if not filtered_master.empty else '0.00')
    st.dataframe(safe_df(filtered_master[['Change_ID','Tower','Process','Scenario_Name','Scenario_Level','Impact_Score','Overall_Change_Category','Readiness_Score','Risk_Score']]), use_container_width=True, hide_index=True)

with tabs[1]:
    st.subheader('Editable master table')
    editable_cols = ['Change_ID','Tower','Process','Scenario_Name','Scenario_Level','As_Is','To_Be', *IMPACT_DIMS, *READINESS_DIMS, *RISK_DIMS, 'Row_Status']
    edited_master = st.data_editor(safe_df(master_df[editable_cols]), use_container_width=True, num_rows='dynamic', hide_index=True, key='master_editor')
    if st.button('Apply master table changes'):
        updated = pd.DataFrame(edited_master)
        updated = ensure_master_schema(updated, st.session_state['weights'])
        baseline_ids = set(st.session_state['baseline_master']['Change_ID'].astype(str))
        updated['Row_Status'] = updated['Change_ID'].astype(str).apply(lambda x: 'Baseline' if x in baseline_ids else 'Custom')
        st.session_state['master_df'] = updated
        st.success('Master table updated and recalculated.')
        st.rerun()


def update_row(change_id: str, updates: dict[str, int]):
    idx = st.session_state['master_df'].index[st.session_state['master_df']['Change_ID'] == change_id]
    if len(idx) == 0:
        return
    for col, val in updates.items():
        st.session_state['master_df'].loc[idx, col] = int(val)
    st.session_state['master_df'].loc[idx, 'Row_Status'] = 'Edited'
    sync_and_recalc()



def show_dimension_label(dim: str):
    guide = DIMENSION_GUIDES[dim]
    left, right = st.columns([6, 1])
    with left:
        st.markdown(f"<div class='section-label'>{guide['label']}</div>", unsafe_allow_html=True)
    with right:
        with st.popover("Guide", use_container_width=True):
            render_dimension_guide(guide['label'], guide['definition'], guide['ratings'])

with tabs[2]:
    st.subheader('Impact assessment')
    options = master_df['Change_ID'].tolist()
    if not options:
        st.info('No changes available.')
    else:
        selected_change = st.selectbox('Select change', options, format_func=lambda cid: f"{cid} | {master_df.loc[master_df['Change_ID']==cid, 'Process'].iloc[0]} | {master_df.loc[master_df['Change_ID']==cid, 'Scenario_Name'].iloc[0]}")
        row = st.session_state['master_df'].loc[st.session_state['master_df']['Change_ID'] == selected_change].iloc[0]
        st.write(f"**As-Is:** {row['As_Is']}")
        st.write(f"**To-Be:** {row['To_Be']}")
        updates = {}
        for dim in IMPACT_DIMS:
            show_dimension_label(dim)
            val = st.radio(' ', options=[1,2,3,4,5], index=int(row[dim])-1, horizontal=True, label_visibility='collapsed', help=DIMENSION_GUIDES[dim]['definition'], key=f"impact_{selected_change}_{dim}")
            st.markdown(f"<div class='descriptor-pill'>{get_rating_descriptor(dim, val)}</div>", unsafe_allow_html=True)
            updates[dim] = val
        if st.button('Apply impact assessment updates'):
            update_row(selected_change, updates)
            st.rerun()
        refreshed = st.session_state['master_df'].loc[st.session_state['master_df']['Change_ID'] == selected_change].iloc[0]
        metric_row('Impact Score', f"{refreshed['Impact_Score']:.2f}", 'Change Category', refreshed['Overall_Change_Category'], 'Row Status', refreshed['Row_Status'])

with tabs[3]:
    st.subheader('Readiness & risk')
    options = master_df['Change_ID'].tolist()
    if not options:
        st.info('No changes available.')
    else:
        selected_change = st.selectbox('Select change', options, key='rr_change')
        row = st.session_state['master_df'].loc[st.session_state['master_df']['Change_ID'] == selected_change].iloc[0]
        c1, c2 = st.columns(2)
        readiness_updates, risk_updates = {}, {}
        with c1:
            st.markdown('#### Readiness')
            for dim in READINESS_DIMS:
                show_dimension_label(dim)
                val = st.radio(' ', [1,2,3,4,5], index=int(row[dim])-1, horizontal=True, label_visibility='collapsed', help=DIMENSION_GUIDES[dim]['definition'], key=f"read_{selected_change}_{dim}")
                st.markdown(f"<div class='descriptor-pill'>{get_rating_descriptor(dim, val)}</div>", unsafe_allow_html=True)
                readiness_updates[dim] = val
        with c2:
            st.markdown('#### Risk')
            for dim in RISK_DIMS:
                show_dimension_label(dim)
                val = st.radio(' ', [1,2,3,4,5], index=int(row[dim])-1, horizontal=True, label_visibility='collapsed', help=DIMENSION_GUIDES[dim]['definition'], key=f"risk_{selected_change}_{dim}")
                st.markdown(f"<div class='descriptor-pill'>{get_rating_descriptor(dim, val)}</div>", unsafe_allow_html=True)
                risk_updates[dim] = val
        if st.button('Apply readiness and risk updates'):
            update_row(selected_change, {**readiness_updates, **risk_updates})
            st.rerun()
        refreshed = st.session_state['master_df'].loc[st.session_state['master_df']['Change_ID'] == selected_change].iloc[0]
        metric_row('Readiness Score', f"{refreshed['Readiness_Score']:.2f}", 'Readiness Label', refreshed['Readiness_Label'], 'Risk Score', f"{refreshed['Risk_Score']:.2f}")
        st.metric('Risk Label', refreshed['Risk_Label'])

with tabs[4]:
    st.subheader('Stakeholder view')
    if master_df.empty:
        st.info('No changes available.')
    else:
        selected_change = st.selectbox('Select change', master_df['Change_ID'].tolist(), key='stakeholder_change')
        child = stakeholder_df[stakeholder_df['Change_ID'] == selected_change].copy()
        edited_child = st.data_editor(safe_df(child if not child.empty else pd.DataFrame(columns=['Change_ID','Stakeholder','Work_Impact','Skill_Impact','Behavior_Impact','Row_Status'])), use_container_width=True, num_rows='dynamic', hide_index=True, key='stakeholder_editor')
        if st.button('Apply stakeholder updates'):
            remaining = st.session_state['stakeholder_df'][st.session_state['stakeholder_df']['Change_ID'] != selected_change].copy()
            edited_child = ensure_stakeholder_schema(pd.DataFrame(edited_child))
            edited_child['Change_ID'] = selected_change
            edited_child['Row_Status'] = edited_child['Row_Status'].replace('Baseline', 'Edited')
            st.session_state['stakeholder_df'] = pd.concat([remaining, edited_child], ignore_index=True)
            sync_and_recalc()
            st.rerun()
        stakeholder_summary = (stakeholder_df.assign(Avg_Impact=stakeholder_df[['Work_Impact','Skill_Impact','Behavior_Impact']].mean(axis=1))
                               .groupby('Stakeholder').agg(Distinct_Changes=('Change_ID','nunique'), Avg_Impact=('Avg_Impact','mean')).reset_index().sort_values(['Distinct_Changes','Avg_Impact'], ascending=False))
        st.dataframe(safe_df(stakeholder_summary), use_container_width=True, hide_index=True)

with tabs[5]:
    st.subheader('Leadership dashboard')
    metric_row('Unique changes', filtered_master['Change_ID'].nunique(), 'Average impact', f"{filtered_master['Impact_Score'].mean():.2f}" if not filtered_master.empty else '0.00', 'Average readiness', f"{filtered_master['Readiness_Score'].mean():.2f}" if not filtered_master.empty else '0.00')
    st.write(build_overview_text(filtered_master))
    if filtered_master.empty:
        st.info('No changes match the current filters.')
    else:
        top_changes = safe_df(filtered_master.sort_values(metric, ascending=False)[['Tower','Process','Scenario_Name',metric,'Impact_Score','Risk_Score']].copy())
        st.markdown('#### Top changes by selected metric')
        st.dataframe(safe_df(top_changes.head(10)), use_container_width=True, hide_index=True)

        dist = filtered_master['Overall_Change_Category'].value_counts().rename_axis('Category').reset_index(name='Count')
        st.markdown('#### Change distribution')
        st.bar_chart(dist.set_index('Category'))

        scatter = alt.Chart(filtered_master).mark_circle(size=120).encode(
            x='Readiness_Score:Q', y='Impact_Score:Q', color='Tower:N',
            tooltip=['Change_ID','Process','Scenario_Name','Impact_Score','Readiness_Score','Risk_Score']
        ).properties(height=350)
        st.altair_chart(scatter, use_container_width=True)

        stakeholder_rank = (filtered_stakeholder.assign(Avg_Impact=filtered_stakeholder[['Work_Impact','Skill_Impact','Behavior_Impact']].mean(axis=1))
            .groupby('Stakeholder').agg(Distinct_Changes=('Change_ID','nunique'), Avg_Impact=('Avg_Impact','mean')).reset_index().sort_values(['Distinct_Changes','Avg_Impact'], ascending=False))
        st.markdown('#### Top impacted stakeholders')
        st.dataframe(safe_df(stakeholder_rank.head(10)), use_container_width=True, hide_index=True)

        st.markdown('#### High impact but low readiness')
        gap = filtered_master[(filtered_master['Impact_Score'] >= 4) & (filtered_master['Readiness_Score'] <= 3)].copy()
        st.dataframe(safe_df(gap[['Change_ID','Tower','Process','Scenario_Name','Impact_Score','Readiness_Score','Risk_Score']].head(10)), use_container_width=True, hide_index=True)

with tabs[6]:
    st.subheader('Export & save')
    excel_bytes = build_excel_export(filtered_master, filtered_stakeholder, filters, st.session_state['weights'])
    st.download_button('Download Excel export', data=excel_bytes, file_name='finance_change_impact_export.xlsx', mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    st.info('The export includes metadata, change summary, stakeholder detail, and readiness & risk sheets.')
