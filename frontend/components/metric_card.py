"""Dashboard metric card component."""


def render_metric_card(column, title, value, change):
    column.markdown(
        f"""
        <div class='metric-box'>
            <div class='m-title'>{title}</div>
            <div class='m-val'>{value}</div>
            <div class='m-change'>{change}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
