"""Render an awareness exercise using only the assigned technique and a greeting."""

from dataclasses import dataclass
from html import escape
from urllib.parse import quote

from fastapi.responses import HTMLResponse


@dataclass(frozen=True)
class Exercise:
    title: str
    example_label: str
    example_value: str
    prompt: str
    options: tuple[str, str]
    explanation: str


EXERCISES = {
    "urgency": Exercise(
        "Account security",
        "Sample alert",
        "Account closes in 10 minutes",
        "What would you check first?",
        ("Account status in the official portal", "The countdown in the message"),
        "A deadline can pressure you into acting quickly. Check your account through a trusted bookmark.",
    ),
    "authority": Exercise(
        "IT support request",
        "Sample ticket",
        "IT-204 · Account review",
        "Which source can verify this ticket?",
        ("The sender’s signature", "The help desk in your company directory"),
        "A title and signature are easy to copy. Contact the help desk through a channel you already trust.",
    ),
    "suspicious_link": Exercise(
        "Document sharing",
        "Sample file",
        "Quarterly planning.pdf",
        "Where would you check that this file exists?",
        ("Your usual document library", "The link in the notification"),
        "Open the document service independently and confirm the request with the sender if the file is missing.",
    ),
    "data_request": Exercise(
        "Information request",
        "Sample project code",
        "DEMO-42",
        "A message requests an employee ID and a project code. Which response would you choose?",
        ("Use only the fictional code DEMO-42", "Verify the request with the sender first"),
        "Check the purpose and recipient before sharing workplace information. DEMO-42 is a fictional training code.",
    ),
    "reporting_awareness": Exercise(
        "Report a suspicious message",
        "Sample subject",
        "Unexpected change to payment details",
        "How would you alert your security team?",
        ("Use the approved reporting channel", "Reply to the sender for confirmation"),
        "Use your organization’s reporting process so the security team can investigate the original message.",
    ),
}

DEFAULT_EXERCISE = Exercise(
    "An unexpected request",
    "Sample message",
    "Please review this request",
    "How would you verify this request?",
    ("Use a known contact channel", "Trust the sender’s display name"),
    "Check the request independently using a contact you already know.",
)


def get_exercise(result) -> Exercise:
    technique = result.selected_persuasion_technique or result.persuasion_technique or ""
    return EXERCISES.get(technique.strip().lower(), DEFAULT_EXERCISE)


def training_page(exercise: Exercise, token: str, name: str = "", answer: int | None = None) -> HTMLResponse:
    if answer is None:
        first_name = name.strip().split(maxsplit=1)[0] if name.strip() else ""
        greeting = f"Hi {escape(first_name)}. " if first_name else ""
        heading = escape(exercise.title)
        action = f"/employee/training/{quote(token, safe='')}"
        options = "".join(
            f'<option value="{index}">{escape(option)}</option>'
            for index, option in enumerate(exercise.options)
        )
        content = f"""
        <p>{greeting}Review the fictional example and choose how you would respond.</p>
        <form method="post" action="{action}" autocomplete="off">
          <div>
            <label for="example">{escape(exercise.example_label)}</label>
            <input id="example" type="text" value="{escape(exercise.example_value)}" readonly>
          </div>
          <div>
            <label for="choice">{escape(exercise.prompt)}</label>
            <select id="choice" name="choice" required aria-describedby="privacy">
              <option value="" selected disabled>Select a response</option>
              {options}
            </select>
          </div>
          <small id="privacy">Only your selected response is recorded.</small>
          <button type="submit">Submit response</button>
        </form>"""
    else:
        heading = "Exercise complete"
        content = (
            f"<p class='selection'>Your response<br><strong>{escape(exercise.options[answer])}</strong></p>"
            f"<p>{escape(exercise.explanation)}</p>"
            "<small>You can close this page.</small>"
        )

    return exercise_html(heading, content)


def exercise_html(heading: str, content: str) -> HTMLResponse:
    """Render a trusted HTML fragment in the security awareness layout."""
    return HTMLResponse(
        f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Security awareness exercise</title>
  <style>
    * {{ box-sizing: border-box }}
    body {{ margin: 0; min-height: 100svh; display: grid; place-items: center;
      background: #eff4f2; color: #162f35; font: 1rem/1.5 system-ui, sans-serif; padding: 1rem }}
    main {{ width: min(100%, 36rem); min-width: 0; background: white; border-radius: 1rem;
      overflow: hidden; box-shadow: 0 1rem 3rem #153b3914; overflow-wrap: anywhere }}
    header {{ display: flex; align-items: center; gap: .7rem; background: #124a46;
      color: white; font-weight: 650; padding: 1rem 7% }}
    header::before {{ content: "✓"; display: grid; place-items: center; flex: 0 0 1.55rem;
      height: 1.55rem; border: 1.5px solid #a1f2c8; color: #a1f2c8; border-radius: 50% }}
    section {{ padding: 7% }}
    h1 {{ margin: 0; line-height: 1.2; font-size: clamp(1.6rem, 5vw, 2rem); letter-spacing: -.035em }}
    p {{ color: #40575b; margin: .75rem 0 1.6rem }}
    form {{ display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.25rem; margin: 0 }}
    label {{ display: block; font-weight: 600; margin-bottom: .45rem }}
    input, select, button {{ width: 100%; font: inherit; min-height: 3.1rem; padding: .7rem .85rem;
      border: 1px solid #90a8a6; border-radius: .55rem; background: white; color: #162f35 }}
    input[readonly], .selection {{ background: #f1f6f5; border-color: #d9e5e2; color: #40575b }}
    .selection {{ padding: 1rem; border-radius: .55rem; margin-top: 1.5rem }}
    select:invalid {{ color: #506563 }}
    select option {{ color: #162f35 }}
    button {{ cursor: pointer; background: #124a46; color: white; border: none; font-weight: 650 }}
    button:hover {{ background: #0b3935 }}
    button:focus-visible, select:focus-visible, input:focus-visible {{ outline: 3px solid #21877e; outline-offset: 3px }}
    small {{ color: #496469; font-size: .875rem }}
  </style>
</head>
<body>
  <main>
    <header>Security awareness exercise</header>
    <section><h1>{heading}</h1>{content}</section>
  </main>
</body>
</html>""",
        headers={
            "Cache-Control": "private, no-store",
            "Referrer-Policy": "no-referrer",
            "Content-Security-Policy": (
                "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; "
                "base-uri 'none'; frame-ancestors 'none'"
            ),
        },
    )
