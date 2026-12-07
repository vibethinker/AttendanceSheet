const formEl = document.getElementById("attendanceForm");
const yearEl = document.getElementById("year");
const monthEl = document.getElementById("month");
const holidayDateEl = document.getElementById("holidayDate");
const holidayLabelEl = document.getElementById("holidayLabel");
const holidayListEl = document.getElementById("holidayList");
const excludedDatesEl = document.getElementById("excludedDates");
const previewBodyEl = document.getElementById("previewTableBody");
const previewSubtitleEl = document.getElementById("previewSubtitle");
const daysBadgeEl = document.getElementById("daysBadge");
const statusEl = document.getElementById("statusMessage");

const tabSingleEl = document.getElementById("tabSingle");
const tabBulkEl = document.getElementById("tabBulk");
const panelSingleEl = document.getElementById("panelSingle");
const panelBulkEl = document.getElementById("panelBulk");
const singleActionsEl = document.getElementById("singleActions");
const bulkActionsEl = document.getElementById("bulkActions");

const btnLangToggleEl = document.getElementById("btnLangToggle");
const langToggleTextEl = document.getElementById("langToggleText");
const btnDownloadEl = document.getElementById("btnDownloadPdf");
const btnPreviewEl = document.getElementById("btnPreviewPdf");
const btnBulkZipEl = document.getElementById("btnBulkZip");
const btnBulkPdfEl = document.getElementById("btnBulkPdf");

const bulkPasteEl = document.getElementById("bulkPasteArea");
const bulkTableBodyEl = document.getElementById("bulkTableBody");
const bulkCountBadgeEl = document.getElementById("bulkCountBadge");
const bulkFileInputEl = document.getElementById("bulkFileInput");

const LANG_STORAGE_KEY = "attendance_ui_lang";

const MONTHS_I18N = {
  en: [
    "January (01)",
    "February (02)",
    "March (03)",
    "April (04)",
    "May (05)",
    "June (06)",
    "July (07)",
    "August (08)",
    "September (09)",
    "October (10)",
    "November (11)",
    "December (12)",
  ],
  ar: [
    "يناير (01)",
    "فبراير (02)",
    "مارس (03)",
    "أبريل (04)",
    "مايو (05)",
    "يونيو (06)",
    "يوليو (07)",
    "أغسطس (08)",
    "سبتمبر (09)",
    "أكتوبر (10)",
    "نوفمبر (11)",
    "ديسمبر (12)",
  ],
};

const MONTHS_AR_NAMES = [
  "",
  "يناير",
  "فبراير",
  "مارس",
  "أبريل",
  "مايو",
  "يونيو",
  "يوليو",
  "أغسطس",
  "سبتمبر",
  "أكتوبر",
  "نوفمبر",
  "ديسمبر",
];

const TRANSLATIONS = {
  en: {
    doc_title: "Attendance Sheet PDF Generator",
    lang_toggle_label: "العربية",
    app_title: "Attendance Sheet PDF Generator",
    app_subtitle:
      "Generate A4 Arabic RTL attendance forms (استمارة حضور وانصراف) with automatic working-day detection.",
    btn_load_sample: "Load Sample (Oct 2026)",
    sec_details: "Employee & Project Details",
    hint_lang_support: "Supports Arabic or English text",
    tab_single: "Single Employee",
    tab_multiple: "Multiple Employees",
    lbl_name: "Name (الاسم) *",
    lbl_company: "Company (الشركة) *",
    lbl_position: "Position (الوظيفة) *",
    lbl_project: "Project Name (اسم المشروع) *",
    lbl_filename:
      "Download Filename Name (optional, e.g. Safvan → Attendance Safvan 2026 October.pdf)",
    ph_name: "e.g. صفوان سي كي",
    ph_company: "e.g. تكنولوجيا الرؤية ش م م",
    ph_position: "e.g. مبرمج",
    ph_project: "e.g. مشروع الانتخابات",
    ph_filename: "Optional English/short name for downloaded PDF filename",
    bulk_format_title: "Excel / CSV Format:",
    bulk_format_cols: "Name | Company | Position | Project Name | Filename (optional)",
    btn_csv_template: "CSV Template",
    btn_import_csv: "Import CSV/TSV",
    btn_load_bulk_sample: "Load Sample Rows",
    lbl_bulk_paste: "Paste directly from Excel (Ctrl+C → Ctrl+V) or CSV",
    ph_bulk_paste:
      "Paste cells copied from Excel (tab-separated) or CSV lines here...\nصفوان سي كي\tتكنولوجيا الرؤية ش م م\tمبرمج\tمشروع الانتخابات\tSafvan",
    bulk_paste_hint:
      "Pasting automatically loads rows into the table below. Header row is skipped if present.",
    btn_add_row: "+ Add Row",
    btn_clear: "Clear",
    th_name: "Name *",
    th_company: "Company *",
    th_position: "Position *",
    th_project: "Project Name *",
    th_filename: "Filename",
    bulk_empty: 'Paste Excel rows above, import a CSV/TSV file, or click "+ Add Row".',
    sec_month_year: "Month & Year",
    hint_shared: "Shared for Single & Multiple Employees",
    lbl_year: "Year *",
    lbl_month: "Month *",
    sec_holidays: "Additional Holidays (Merged Row Label)",
    hint_holidays: "Row stays in sheet; In / Out / Notes merge with your text",
    ph_holiday_label: "Holiday text (e.g. إجازة رسمية or National Day)",
    btn_add_holiday: "+ Add Holiday",
    sec_advanced: "Advanced Options (Signatory & Workweek)",
    lbl_signatory_name: "Signatory Name",
    lbl_signatory_title: "Signatory Title",
    lbl_weekends: "Weekend Days (automatically excluded from rows)",
    wd_sun: "Sun",
    wd_mon: "Mon",
    wd_tue: "Tue",
    wd_wed: "Wed",
    wd_thu: "Thu",
    wd_fri: "Fri",
    wd_sat: "Sat",
    lbl_excluded: "Completely Excluded Dates (optional, comma-separated YYYY-MM-DD)",
    btn_preview_pdf: "Preview PDF",
    btn_download_pdf: "Download PDF",
    btn_bulk_pdf: "Download Combined PDF",
    btn_bulk_zip: "Download ZIP (All PDFs)",
    sec_preview: "Working Days Preview",
    preview_loading: "Loading schedule...",
    preview_empty: "Select year and month to preview days.",
    preview_no_days: "No working days match the current weekend/exclusion settings.",
    th_day: "Day (اليوم)",
    th_date: "Date",
    th_row_mode: "Row Mode",
    row_mode_normal: "In / Out / Notes",
    days_badge: (n) => `${n} working days`,
    preview_sub: (monthName, monthNum, year) =>
      `${monthName} ${year} • Page 1 (1–10) / Page 2 (11+)`,
    err_holiday_date: "Please select a holiday date.",
    err_holiday_label: "Please enter text to display in the merged holiday row.",
    err_bulk_empty: "Please add or paste at least one employee row in the Multiple Employees tab.",
    err_bulk_row_missing: (rowNum) =>
      `Row ${rowNum} is missing required fields (Name, Company, Position, Project Name).`,
    err_preview_fail: "Failed to calculate working days.",
    err_pdf_fail: "Failed to generate PDF.",
    err_bulk_fail: "Bulk generation failed.",
    ph_grid_name: "Name",
    ph_grid_company: "Company",
    ph_grid_position: "Position",
    ph_grid_project: "Project Name",
    ph_grid_filename: "Optional",
  },
  ar: {
    doc_title: "مولد استمارات الحضور والانصراف PDF",
    lang_toggle_label: "English",
    app_title: "مولد استمارات الحضور والانصراف",
    app_subtitle:
      "إنشاء استمارات حضور وانصراف بصيغة PDF (A4) مع احتساب أيام العمل الرسمية تلقائياً.",
    btn_load_sample: "تعبئة مثال (أكتوبر 2026)",
    sec_details: "بيانات الموظف والمشروع",
    hint_lang_support: "يدعم النصوص العربية والإنجليزية",
    tab_single: "موظف واحد",
    tab_multiple: "عدة موظفين",
    lbl_name: "الاسم *",
    lbl_company: "الشركة *",
    lbl_position: "الوظيفة *",
    lbl_project: "اسم المشروع *",
    lbl_filename:
      "اسم الملف عند التحميل (اختياري، مثال: Safvan ← Attendance Safvan 2026 October.pdf)",
    ph_name: "مثال: صفوان سي كي",
    ph_company: "مثال: تكنولوجيا الرؤية ش م م",
    ph_position: "مثال: مبرمج",
    ph_project: "مثال: مشروع الانتخابات",
    ph_filename: "اسم إنجليزي مختصر لملف التحميل (اختياري)",
    bulk_format_title: "تنسيق الإكسل / CSV:",
    bulk_format_cols: "الاسم | الشركة | الوظيفة | اسم المشروع | اسم الملف (اختياري)",
    btn_csv_template: "قالب CSV",
    btn_import_csv: "استيراد CSV/TSV",
    btn_load_bulk_sample: "تعبئة بيانات تجريبية",
    lbl_bulk_paste: "الصق البيانات مباشرة من إكسل (Ctrl+C ثم Ctrl+V) أو CSV",
    ph_bulk_paste:
      "الصق الخلايا المنسوخة من إكسل أو أسطر CSV هنا...\nصفوان سي كي\tتكنولوجيا الرؤية ش م م\tمبرمج\tمشروع الانتخابات\tSafvan",
    bulk_paste_hint:
      "يتم تحميل الصفوف تلقائياً في الجدول أدناه عند اللصق، ويتم تجاهل صف العناوين تلقائياً.",
    btn_add_row: "+ إضافة صف",
    btn_clear: "مسح",
    th_name: "الاسم *",
    th_company: "الشركة *",
    th_position: "الوظيفة *",
    th_project: "اسم المشروع *",
    th_filename: "اسم الملف",
    bulk_empty: 'الصق صفوف إكسل أعلاه، أو استورد ملف CSV/TSV، أو اضغط "+ إضافة صف".',
    sec_month_year: "الشهر والسنة",
    hint_shared: "مشترك للموظف الواحد وعدة موظفين",
    lbl_year: "السنة *",
    lbl_month: "الشهر *",
    sec_holidays: "إجازات إضافية (دمج الصف بنص مخصص)",
    hint_holidays: "يبقى الصف في الجدول وتُدمج خانات الحضور والانصراف والملاحظات",
    ph_holiday_label: "نص الإجازة (مثال: إجازة رسمية أو اليوم الوطني)",
    btn_add_holiday: "+ إضافة إجازة",
    sec_advanced: "خيارات متقدمة (المُعتمد وأيام الإجازة الأسبوعية)",
    lbl_signatory_name: "اسم المسؤول المُعتمد",
    lbl_signatory_title: "المسمى الوظيفي للمُعتمد",
    lbl_weekends: "أيام الإجازة الأسبوعية (تُستبعد تلقائياً من الجدول)",
    wd_sun: "الأحد",
    wd_mon: "الإثنين",
    wd_tue: "الثلاثاء",
    wd_wed: "الأربعاء",
    wd_thu: "الخميس",
    wd_fri: "الجمعة",
    wd_sat: "السبت",
    lbl_excluded: "تواريخ مستبعدة بالكامل (اختياري، مفصولة بفاصلة YYYY-MM-DD)",
    btn_preview_pdf: "معاينة PDF",
    btn_download_pdf: "تحميل PDF",
    btn_bulk_pdf: "تحميل ملف PDF مدمج",
    btn_bulk_zip: "تحميل ملف ZIP (جميع الملفات)",
    sec_preview: "معاينة أيام العمل",
    preview_loading: "جاري تحميل الجدول...",
    preview_empty: "اختر السنة والشهر لمعاينة أيام العمل.",
    preview_no_days: "لا توجد أيام عمل مطابقة لإعدادات الإجازات الحالية.",
    th_day: "اليوم",
    th_date: "التاريخ",
    th_row_mode: "نوع الصف",
    row_mode_normal: "حضور / انصراف / ملاحظات",
    days_badge: (n) => `${n} يوم عمل`,
    preview_sub: (_monthName, monthNum, year) =>
      `${MONTHS_AR_NAMES[monthNum]} ${year} • الصفحة 1 (1–10) / الصفحة 2 (11+)`,
    err_holiday_date: "يرجى اختيار تاريخ الإجازة.",
    err_holiday_label: "يرجى إدخال نص الإجازة لعرضه في الصف المدمج.",
    err_bulk_empty: "يرجى إضافة أو لصق صف موظف واحد على الأقل في تبويب عدة موظفين.",
    err_bulk_row_missing: (rowNum) =>
      `الصف رقم ${rowNum} ينقصه بيانات مطلوبة (الاسم، الشركة، الوظيفة، اسم المشروع).`,
    err_preview_fail: "تعذر احتساب أيام العمل.",
    err_pdf_fail: "تعذر إنشاء ملف PDF.",
    err_bulk_fail: "تعذر إنشاء الملفات الجماعية.",
    ph_grid_name: "الاسم",
    ph_grid_company: "الشركة",
    ph_grid_position: "الوظيفة",
    ph_grid_project: "اسم المشروع",
    ph_grid_filename: "اختياري",
  },
};

/** @type {"en" | "ar"} */
let currentLang = "en";

/** @type {"single" | "bulk"} */
let activeTab = "single";

/** @type {Array<{date: string, label: string}>} */
let holidays = [];

/** @type {Array<{name: string, company: string, position: string, project_name: string, filename_name: string}>} */
let bulkEmployees = [];

/** @type {any} */
let lastPreviewData = null;

function t(key) {
  return TRANSLATIONS[currentLang][key] ?? TRANSLATIONS.en[key] ?? key;
}

function applyLanguage(lang) {
  currentLang = lang === "ar" ? "ar" : "en";
  try {
    localStorage.setItem(LANG_STORAGE_KEY, currentLang);
  } catch {
    // ignore storage restriction
  }

  document.documentElement.lang = currentLang;
  document.documentElement.dir = currentLang === "ar" ? "rtl" : "ltr";
  document.title = t("doc_title");
  langToggleTextEl.textContent = t("lang_toggle_label");

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    if (key) {
      el.textContent = t(key);
    }
  });

  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    const key = el.getAttribute("data-i18n-placeholder");
    if (key) {
      el.setAttribute("placeholder", t(key));
    }
  });

  // Update month dropdown labels cleanly while preserving selected value
  const selectedMonth = monthEl.value;
  Array.from(monthEl.options).forEach((opt, idx) => {
    if (MONTHS_I18N[currentLang][idx]) {
      opt.textContent = MONTHS_I18N[currentLang][idx];
    }
  });
  monthEl.value = selectedMonth;

  renderBulkTable();
  if (lastPreviewData) {
    renderPreview(lastPreviewData);
  }
}

function pad2(n) {
  return String(n).padStart(2, "0");
}

function showError(msg) {
  statusEl.textContent = msg;
  statusEl.hidden = false;
}

function clearError() {
  statusEl.textContent = "";
  statusEl.hidden = true;
}

function switchTab(mode) {
  activeTab = mode;
  clearError();
  const isSingle = mode === "single";

  tabSingleEl.classList.toggle("active", isSingle);
  tabSingleEl.setAttribute("aria-selected", String(isSingle));
  tabBulkEl.classList.toggle("active", !isSingle);
  tabBulkEl.setAttribute("aria-selected", String(!isSingle));

  panelSingleEl.hidden = !isSingle;
  panelBulkEl.hidden = isSingle;
  singleActionsEl.hidden = !isSingle;
  bulkActionsEl.hidden = isSingle;
}

function getSelectedWeekends() {
  return Array.from(
    document.querySelectorAll('#weekendChecks input[type="checkbox"]:checked')
  ).map((cb) => Number(cb.value));
}

function getExcludedDates() {
  return excludedDatesEl.value
    .split(",")
    .map((s) => s.trim())
    .filter((s) => /^\d{4}-\d{2}-\d{2}$/.test(s));
}

function syncHolidayDateBounds() {
  const year = Number(yearEl.value) || 2026;
  const month = Number(monthEl.value) || 10;
  const lastDay = new Date(year, month, 0).getDate();
  const minStr = `${year}-${pad2(month)}-01`;
  const maxStr = `${year}-${pad2(month)}-${pad2(lastDay)}`;
  holidayDateEl.min = minStr;
  holidayDateEl.max = maxStr;
  if (!holidayDateEl.value || holidayDateEl.value < minStr || holidayDateEl.value > maxStr) {
    holidayDateEl.value = minStr;
  }
}

function renderHolidayChips() {
  holidayListEl.innerHTML = "";
  holidays.forEach((h, idx) => {
    const li = document.createElement("li");
    li.className = "chip";

    const span = document.createElement("span");
    span.textContent = `${h.date} — ${h.label}`;
    li.appendChild(span);

    const removeBtn = document.createElement("button");
    removeBtn.type = "button";
    removeBtn.setAttribute("aria-label", `Remove ${h.date}`);
    removeBtn.textContent = "×";
    removeBtn.addEventListener("click", () => {
      holidays.splice(idx, 1);
      renderHolidayChips();
      refreshPreview();
    });
    li.appendChild(removeBtn);

    holidayListEl.appendChild(li);
  });
}

/* ---------- Bulk Excel / CSV Parser & Editable Table ---------- */

function parseDelimitedLine(line, delimiter) {
  const cells = [];
  let current = "";
  let inQuotes = false;

  for (let i = 0; i < line.length; i += 1) {
    const ch = line[i];
    if (ch === '"') {
      if (inQuotes && line[i + 1] === '"') {
        current += '"';
        i += 1;
      } else {
        inQuotes = !inQuotes;
      }
    } else if (ch === delimiter && !inQuotes) {
      cells.push(current.trim());
      current = "";
    } else {
      current += ch;
    }
  }
  cells.push(current.trim());
  return cells;
}

function isHeaderRow(cells) {
  if (!cells.length) return false;
  const first = cells[0].toLowerCase();
  const second = (cells[1] || "").toLowerCase();
  return (
    (["name", "employee", "employee name", "الاسم"].includes(first) &&
      ["company", "الشركة", ""].includes(second)) ||
    (first === "name" && second === "company")
  );
}

function parseBulkText(rawText) {
  const lines = rawText
    .replace(/^\uFEFF/, "")
    .split(/\r?\n/)
    .map((l) => l.trimEnd())
    .filter((l) => l.trim().length > 0);

  if (!lines.length) {
    return [];
  }

  let delimiter = "\t";
  if (!lines[0].includes("\t")) {
    delimiter = lines[0].includes(",") ? "," : lines[0].includes(";") ? ";" : "\t";
  }

  const rows = [];
  lines.forEach((line, idx) => {
    const cols = parseDelimitedLine(line, delimiter);
    if (idx === 0 && isHeaderRow(cols)) {
      return;
    }
    if (cols.every((c) => !c)) {
      return;
    }
    rows.push({
      name: cols[0] || "",
      company: cols[1] || "",
      position: cols[2] || "",
      project_name: cols[3] || "",
      filename_name: cols[4] || "",
    });
  });
  return rows;
}

function renderBulkTable() {
  bulkCountBadgeEl.textContent = String(bulkEmployees.length);
  bulkTableBodyEl.innerHTML = "";

  if (bulkEmployees.length === 0) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 7;
    td.className = "empty-cell";
    td.textContent = t("bulk_empty");
    tr.appendChild(td);
    bulkTableBodyEl.appendChild(tr);
    return;
  }

  bulkEmployees.forEach((emp, idx) => {
    const tr = document.createElement("tr");

    const tdNum = document.createElement("td");
    tdNum.textContent = String(idx + 1);
    tr.appendChild(tdNum);

    const fields = [
      { key: "name", dir: "auto", placeholder: t("ph_grid_name") },
      { key: "company", dir: "auto", placeholder: t("ph_grid_company") },
      { key: "position", dir: "auto", placeholder: t("ph_grid_position") },
      { key: "project_name", dir: "auto", placeholder: t("ph_grid_project") },
      { key: "filename_name", dir: "ltr", placeholder: t("ph_grid_filename") },
    ];

    fields.forEach((f) => {
      const td = document.createElement("td");
      const input = document.createElement("input");
      input.type = "text";
      input.dir = f.dir;
      input.placeholder = f.placeholder;
      input.value = emp[f.key] || "";
      input.addEventListener("input", (e) => {
        bulkEmployees[idx][f.key] = e.target.value;
      });
      td.appendChild(input);
      tr.appendChild(td);
    });

    const tdDel = document.createElement("td");
    const delBtn = document.createElement("button");
    delBtn.type = "button";
    delBtn.className = "row-del-btn";
    delBtn.title = "Remove row";
    delBtn.textContent = "×";
    delBtn.addEventListener("click", () => {
      bulkEmployees.splice(idx, 1);
      renderBulkTable();
    });
    tdDel.appendChild(delBtn);
    tr.appendChild(tdDel);

    bulkTableBodyEl.appendChild(tr);
  });
}

function applyBulkText(text) {
  bulkEmployees = parseBulkText(text);
  renderBulkTable();
}

/* ---------- Preview Schedule ---------- */

function renderPreview(data) {
  daysBadgeEl.textContent = t("days_badge")(data.total_working_days);
  previewSubtitleEl.textContent = t("preview_sub")(data.month_name, data.month, data.year);

  previewBodyEl.innerHTML = "";
  if (data.days.length === 0) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 4;
    td.className = "empty-cell";
    td.textContent = t("preview_no_days");
    tr.appendChild(td);
    previewBodyEl.appendChild(tr);
    return;
  }

  data.days.forEach((d) => {
    const tr = document.createElement("tr");
    if (d.holiday_text) {
      tr.classList.add("holiday-row");
    }
    if (d.serial === 10 && data.days.length > 10) {
      tr.classList.add("page-break-row");
    }

    const tdSerial = document.createElement("td");
    tdSerial.textContent = String(d.serial);

    const tdDay = document.createElement("td");
    tdDay.dir = "rtl";
    tdDay.textContent = d.day_ar;

    const tdDate = document.createElement("td");
    tdDate.dir = "ltr";
    tdDate.textContent = d.date_iso;

    const tdMode = document.createElement("td");
    if (d.holiday_text) {
      const pill = document.createElement("span");
      pill.className = "holiday-pill";
      pill.dir = "auto";
      pill.textContent = d.holiday_text;
      tdMode.appendChild(pill);
    } else {
      tdMode.textContent = t("row_mode_normal");
      tdMode.className = "muted";
    }

    tr.append(tdSerial, tdDay, tdDate, tdMode);
    previewBodyEl.appendChild(tr);
  });
}

async function refreshPreview() {
  const year = Number(yearEl.value);
  const month = Number(monthEl.value);
  if (!year || year < 1900 || year > 2100 || !month) {
    return;
  }

  const holidayMap = {};
  holidays.forEach((h) => {
    holidayMap[h.date] = h.label;
  });

  const params = new URLSearchParams({
    year: String(year),
    month: String(month),
    weekend_days: getSelectedWeekends().join(","),
    excluded_dates: getExcludedDates().join(","),
    holidays: JSON.stringify(holidayMap),
  });

  try {
    const res = await fetch(`/api/preview-days?${params.toString()}`);
    if (!res.ok) {
      throw new Error(t("err_preview_fail"));
    }
    const data = await res.json();
    lastPreviewData = data;
    renderPreview(data);
  } catch (err) {
    previewBodyEl.innerHTML = `<tr><td colspan="4" class="empty-cell">${err.message}</td></tr>`;
  }
}

/* ---------- Download / API Calls ---------- */

function extractFilenameFromHeader(headerValue, fallback) {
  if (!headerValue) return fallback;
  const utf8Match = headerValue.match(/filename\*=UTF-8''([^;]+)/i);
  if (utf8Match && utf8Match[1]) {
    try {
      return decodeURIComponent(utf8Match[1]);
    } catch {
      return fallback;
    }
  }
  const plainMatch = headerValue.match(/filename="([^"]+)"/i);
  return plainMatch && plainMatch[1] ? plainMatch[1] : fallback;
}

function triggerBlobDownload(blob, filename) {
  const blobUrl = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = blobUrl;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(blobUrl), 60_000);
}

function setButtonsBusy(busy) {
  btnDownloadEl.disabled = busy;
  btnPreviewEl.disabled = busy;
  btnBulkZipEl.disabled = busy;
  btnBulkPdfEl.disabled = busy;
}

function getSharedPayload() {
  return {
    year: Number(yearEl.value),
    month: Number(monthEl.value),
    signatory_name: document.getElementById("signatoryName").value.trim(),
    signatory_title: document.getElementById("signatoryTitle").value.trim(),
    weekend_days: getSelectedWeekends(),
    excluded_dates: getExcludedDates(),
    holidays,
  };
}

async function parseErrorDetail(res, fallback) {
  try {
    const errJson = await res.json();
    if (errJson.detail) {
      return Array.isArray(errJson.detail)
        ? errJson.detail.map((e) => e.msg).join(", ")
        : errJson.detail;
    }
  } catch {
    // ignore
  }
  return fallback;
}

async function requestSinglePdf(inline) {
  clearError();
  const singleInputs = [
    document.getElementById("name"),
    document.getElementById("company"),
    document.getElementById("position"),
    document.getElementById("projectName"),
    yearEl,
    monthEl,
  ];
  for (const el of singleInputs) {
    if (!el.reportValidity()) return;
  }

  const payload = {
    ...getSharedPayload(),
    name: document.getElementById("name").value.trim(),
    company: document.getElementById("company").value.trim(),
    position: document.getElementById("position").value.trim(),
    project_name: document.getElementById("projectName").value.trim(),
    filename_name: document.getElementById("filenameName").value.trim() || null,
    inline,
  };

  setButtonsBusy(true);
  try {
    const res = await fetch("/api/generate-pdf", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      throw new Error(await parseErrorDetail(res, t("err_pdf_fail")));
    }

    const blob = await res.blob();
    if (inline) {
      const blobUrl = URL.createObjectURL(blob);
      window.open(blobUrl, "_blank", "noopener");
      setTimeout(() => URL.revokeObjectURL(blobUrl), 60_000);
    } else {
      const filename = extractFilenameFromHeader(
        res.headers.get("Content-Disposition"),
        `Attendance ${payload.filename_name || payload.name} ${payload.year}.pdf`
      );
      triggerBlobDownload(blob, filename);
    }
  } catch (err) {
    showError(err.message);
  } finally {
    setButtonsBusy(false);
  }
}

async function requestBulkOutput(outputMode) {
  clearError();
  if (!yearEl.reportValidity() || !monthEl.reportValidity()) return;

  if (bulkEmployees.length === 0) {
    showError(t("err_bulk_empty"));
    return;
  }

  const cleaned = [];
  for (let i = 0; i < bulkEmployees.length; i += 1) {
    const e = bulkEmployees[i];
    const row = {
      name: (e.name || "").trim(),
      company: (e.company || "").trim(),
      position: (e.position || "").trim(),
      project_name: (e.project_name || "").trim(),
      filename_name: (e.filename_name || "").trim() || null,
    };
    if (!row.name || !row.company || !row.position || !row.project_name) {
      showError(t("err_bulk_row_missing")(i + 1));
      return;
    }
    cleaned.push(row);
  }

  const payload = {
    ...getSharedPayload(),
    employees: cleaned,
    output_mode: outputMode,
  };

  setButtonsBusy(true);
  try {
    const res = await fetch("/api/generate-bulk", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      throw new Error(await parseErrorDetail(res, t("err_bulk_fail")));
    }

    const blob = await res.blob();
    const ext = outputMode === "zip" ? "zip" : "pdf";
    const filename = extractFilenameFromHeader(
      res.headers.get("Content-Disposition"),
      `Attendance Bulk ${payload.year}.${ext}`
    );
    triggerBlobDownload(blob, filename);
  } catch (err) {
    showError(err.message);
  } finally {
    setButtonsBusy(false);
  }
}

/* ---------- Event Listeners ---------- */

btnLangToggleEl.addEventListener("click", () => {
  applyLanguage(currentLang === "en" ? "ar" : "en");
});

tabSingleEl.addEventListener("click", () => switchTab("single"));
tabBulkEl.addEventListener("click", () => switchTab("bulk"));

bulkPasteEl.addEventListener("input", () => {
  applyBulkText(bulkPasteEl.value);
});

bulkFileInputEl.addEventListener("change", (e) => {
  const file = e.target.files?.[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    const text = String(reader.result || "");
    bulkPasteEl.value = text;
    applyBulkText(text);
  };
  reader.readAsText(file, "UTF-8");
  bulkFileInputEl.value = "";
});

document.getElementById("btnAddEmptyRow").addEventListener("click", () => {
  bulkEmployees.push({
    name: "",
    company: "",
    position: "",
    project_name: "",
    filename_name: "",
  });
  renderBulkTable();
});

document.getElementById("btnClearBulk").addEventListener("click", () => {
  bulkPasteEl.value = "";
  bulkEmployees = [];
  renderBulkTable();
});

document.getElementById("btnDownloadTemplate").addEventListener("click", () => {
  const csvContent =
    "\uFEFF" +
    [
      "Name,Company,Position,Project Name,Filename",
      '"صفوان سي كي","تكنولوجيا الرؤية ش م م","مبرمج","مشروع الانتخابات","Safvan"',
      '"علي بن سالم","تكنولوجيا الرؤية ش م م","مهندس برمجيات","نظام الحضور","Ali"',
    ].join("\r\n");
  const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
  triggerBlobDownload(blob, "attendance_bulk_template.csv");
});

document.getElementById("btnLoadBulkSample").addEventListener("click", () => {
  const sampleTsv = [
    "Name\tCompany\tPosition\tProject Name\tFilename",
    "صفوان سي كي\tتكنولوجيا الرؤية ش م م\tمبرمج\tمشروع الانتخابات\tSafvan",
    "علي بن سالم الحارثي\tتكنولوجيا الرؤية ش م م\tمحلل نظم\tمنصة الخدمات\tAli",
    "سارة بنت محمد\tتكنولوجيا الرؤية ش م م\tمصممة واجهات\tمنصة الخدمات\tSara",
  ].join("\n");
  bulkPasteEl.value = sampleTsv;
  applyBulkText(sampleTsv);
});

document.getElementById("btnAddHoliday").addEventListener("click", () => {
  clearError();
  const dateVal = holidayDateEl.value;
  const labelVal = holidayLabelEl.value.trim();
  if (!dateVal) {
    showError(t("err_holiday_date"));
    return;
  }
  if (!labelVal) {
    showError(t("err_holiday_label"));
    return;
  }

  const existing = holidays.findIndex((h) => h.date === dateVal);
  if (existing >= 0) {
    holidays[existing].label = labelVal;
  } else {
    holidays.push({ date: dateVal, label: labelVal });
  }
  holidayLabelEl.value = "";
  renderHolidayChips();
  refreshPreview();
});

document.getElementById("btnLoadSample").addEventListener("click", () => {
  clearError();
  document.getElementById("name").value = "صفوان سي كي";
  document.getElementById("company").value = "تكنولوجيا الرؤية ش م م";
  document.getElementById("position").value = "مبرمج";
  document.getElementById("projectName").value = "مشروع الانتخابات";
  document.getElementById("filenameName").value = "Safvan";
  yearEl.value = "2026";
  monthEl.value = "10";
  holidays = [];
  excludedDatesEl.value = "";
  document.querySelectorAll('#weekendChecks input[type="checkbox"]').forEach((cb) => {
    cb.checked = cb.value === "4" || cb.value === "5";
  });
  renderHolidayChips();
  syncHolidayDateBounds();
  refreshPreview();
});

formEl.addEventListener("submit", (e) => {
  e.preventDefault();
  if (activeTab === "single") {
    requestSinglePdf(false);
  } else {
    requestBulkOutput("zip");
  }
});

btnPreviewEl.addEventListener("click", () => requestSinglePdf(true));
btnBulkZipEl.addEventListener("click", () => requestBulkOutput("zip"));
btnBulkPdfEl.addEventListener("click", () => requestBulkOutput("pdf"));

[yearEl, monthEl, excludedDatesEl].forEach((el) => {
  el.addEventListener("change", () => {
    syncHolidayDateBounds();
    refreshPreview();
  });
});

document.querySelectorAll('#weekendChecks input[type="checkbox"]').forEach((cb) => {
  cb.addEventListener("change", refreshPreview);
});

// Initialize default year/month dynamically, prefill Safvan values, and apply saved language
(function init() {
  document.getElementById("name").value = "صفوان سي كي";
  document.getElementById("company").value = "تكنولوجيا الرؤية ش م م";
  document.getElementById("position").value = "مبرمج";
  document.getElementById("projectName").value = "مشروع الانتخابات";
  document.getElementById("filenameName").value = "Safvan";

  const now = new Date();
  yearEl.value = String(now.getFullYear());
  monthEl.value = String(now.getMonth() + 1);

  let savedLang = "en";
  try {
    savedLang = localStorage.getItem(LANG_STORAGE_KEY) || "en";
  } catch {
    savedLang = "en";
  }
  applyLanguage(savedLang);
  syncHolidayDateBounds();
  refreshPreview();
})();
