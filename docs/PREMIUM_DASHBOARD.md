# JyotiSangam Dashboard Structure

## Approved top-level navigation

The app has exactly five independent dashboards:

1. **Home** — the single shared entry point for name, date of birth, time of birth and birthplace. The completion indicator reports how many of the four required fields are filled.
2. **Kundali** — eight technical chart sections (D1, D9, planetary positions, Lagna, Nakshatra, Vimshottari Dasha, Yogas and Bhava analysis) and eight life-area sections. The Kundali dashboard prepares a Kundali report in the Reports dashboard; it does not create a second report-generation workflow.
3. **Prediction Reports** — the six preserved report choices: Overall Prediction, Details Report, current-year Yearly Predictions, current-year Monthly Prediction, Advanced Forecast (next five years), and Traditional Remedies & Guidance. Report language and reading type are selected here.
4. **Horoscope Matching** — a separate dashboard for the planned bride/groom matching workflow. The current screen is an overview only; separate bride/groom data entry and compatibility calculations are not yet implemented.
5. **Settings** — an independent information dashboard for current language, online birthplace lookup and session-history/privacy behaviour. Persistent preference controls are not yet implemented.

Home birth details are reused when navigating to Kundali and Prediction Reports; users should not need to re-enter the same person's details for those workflows.

## Secondary workflows

- **Report history** is opened from the Reports dashboard and is not a sixth top-level dashboard.
- **Guided palm observations** are opened from Reports and are not a separate top-level Palmistry or Insights dashboard.
- Horoscope Matching requires its own bride and groom birth details; it must not reuse the single-person Home form as if it represented both partners.

## Navigation and usability rules

- Keep the five top-level destinations stable and clearly labelled.
- Keep the Home screen focused on shared birth details and clear next steps.
- Do not duplicate the birth-details form across Kundali and Reports.
- Do not mix Horoscope Matching into the single-person Kundali report.
- Keep report selection and Generate actions in Prediction Reports.
- Use scrollable content for long chart/section lists and ensure buttons remain reachable on small Android screens.
- Use the approved midnight-indigo and antique-gold visual direction with a low-opacity watermark behind, never over, readable controls and text.
- A control must not look actionable unless it performs a real action. Mark incomplete workflows as planned or informational rather than presenting fake controls.

## Functional boundaries

The report engine continues to provide implemented methods and clearly labels simplified or incomplete techniques. Palmistry remains user-entered descriptive observations; no automatic palm-photo recognition is claimed. Forecasts and remedies are traditional reflective guidance, not guaranteed outcomes. The app can open without internet, but named birthplace resolution for astrology-dependent reports requires online access. There is no offline birthplace-resolution fallback. Session history is held in memory only and is cleared when the app closes.
