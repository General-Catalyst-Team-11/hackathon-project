export const publicRecord = "Public record (Mimilabs, real CMS data)";

export function sourceLabels(text) {
  return String(text ?? "")
    .replace(/CMS (?:4pq5-n9py|fykj-qjee)(?: · snf_nyc_metro\.csv|, CCN \d+)?/g, publicRecord)
    .replace(/CMS Provider Information, processed /g, "Staffing data as of ")
    .replace(/\bPatient referral\b/g, "Discharge summary")
    .replace(/(?:SYNTHETIC )?snf_capabilities_synthetic\.csv(?:, CCN \d+)?/gi, "Facility profile")
    .replace(/snf_business_criteria\.json/g, "Our criteria")
    .replace(/(?:patients\/[\w-]+\/)?patient_record\.json(?: episode, hospital_discharge stage|, )?/g, (label) =>
      label.endsWith(", ") ? "Patient chart · " : "Patient chart")
    .replace(/CMS TEAM model \([^\n]*?\.md\)/g, "CMS TEAM model")
    .replace(/hospital setting \(matches the existing approve-plan \/ deny-plan flow\)/g, "Hospital settings")
    .replace(/\b(?:engine\/rules\.json|rules_engine)\b/g, "Clinical guidelines")
    .replace(/\bDOC-\d+[\w-]*\b/g, "Chart note")
    .replace(/\bpatient_profile\b/g, "Patient profile");
}

export function periodLabel(text) {
  return String(text ?? "").replace(/^CMS Provider Information, processed /, "Staffing data as of ");
}
