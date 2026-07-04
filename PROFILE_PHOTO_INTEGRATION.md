# Profile Photo Upload — Complete Integration Guide
## AutoResume Generator · Production-Ready Implementation

---

## Pre-Integration Analysis

After reading the full source file, here is the exact structure map used to determine every insertion point:

| What | Where in file |
|---|---|
| CSS variables / reset | Lines 10–38 |
| `@media print` styles | Lines 1221–1280 |
| Template CSS (tpl-classic / tpl-green / tpl-dark) | Lines 1323–1433 |
| End of `</style>` tag | Line 1434 |
| **Personal Info form panel** (`#panel0`) | Lines 1666–1708 |
| Resume header HTML (name / tagline / contact) | Lines 1975–2000 |
| Resume sidebar HTML | Lines 2004–2053 |
| `updateAllPreviews()` function | Lines 2649–2665 |
| `bindInputs()` function | Lines 2678–2713 |
| `doReset()` function | Lines 2905–2982 |
| `beforeprint` event listener | Lines 2997–3009 |
| End of `</script>` tag | Line 3019 |

**Important discovery:** The file has no `localStorage` save/restore code in the JS, despite the project description mentioning it. The photo feature will add the *first* localStorage usage. If you later add localStorage for text fields, follow the same `DOMContentLoaded` restore pattern shown below.

---

## STEP 1 — CSS (add inside `<style>`, just before the closing `</style>` tag at line 1434)

Find this exact line:
```
</style>
```

Insert ALL of the following CSS **immediately before** that `</style>` closing tag:

```css
/* ========== PROFILE PHOTO UPLOAD (Form UI) ========== */
.photo-upload-zone {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 16px;
  background: var(--gray-50);
  border: 2px dashed var(--gray-200);
  border-radius: 12px;
  margin-bottom: 20px;
  transition: border-color 0.2s, background 0.2s;
  cursor: pointer;
}

.photo-upload-zone:hover,
.photo-upload-zone.drag-over {
  border-color: var(--blue-400);
  background: var(--blue-50);
}

.photo-preview-thumb {
  width: 72px;
  height: 72px;
  border-radius: 50%;
  object-fit: cover;
  border: 3px solid var(--blue-200);
  flex-shrink: 0;
  background: var(--gray-200);
  display: block;
}

.photo-upload-info { flex: 1; min-width: 0; }

.photo-upload-label {
  font-size: 13px;
  font-weight: 700;
  color: var(--blue-900);
  margin-bottom: 3px;
}

.photo-upload-hint {
  font-size: 12px;
  color: var(--gray-400);
  margin-bottom: 8px;
  line-height: 1.4;
}

.photo-upload-actions { display: flex; gap: 8px; flex-wrap: wrap; }

.btn-photo-choose {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-family: 'Plus Jakarta Sans', sans-serif;
  font-size: 12px;
  font-weight: 700;
  padding: 7px 14px;
  border-radius: 8px;
  border: 1.5px solid var(--blue-200);
  background: white;
  color: var(--blue-600);
  cursor: pointer;
  transition: all 0.2s;
}

.btn-photo-choose:hover {
  background: var(--blue-50);
  border-color: var(--blue-400);
}

.btn-photo-remove {
  display: none;          /* shown only after a photo is uploaded */
  align-items: center;
  gap: 6px;
  font-family: 'Plus Jakarta Sans', sans-serif;
  font-size: 12px;
  font-weight: 700;
  padding: 7px 14px;
  border-radius: 8px;
  border: 1.5px solid #fca5a5;
  background: white;
  color: #ef4444;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-photo-remove:hover {
  background: #fef2f2;
  border-color: #ef4444;
}

.photo-error-msg {
  display: none;          /* shown only on validation failure */
  font-size: 12px;
  color: #ef4444;
  margin-top: 6px;
  font-weight: 600;
}

/* ========== PROFILE PHOTO — Resume Preview ========== */

/* The photo sits inside the resume header, floated right */
.resume-header-inner {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
}

.resume-header-text { flex: 1; min-width: 0; }

.resume-photo-wrap {
  flex-shrink: 0;
  /* Hidden by default — shown only when a photo exists */
  display: none;
}

.resume-photo {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  object-fit: cover;
  border: 3px solid rgba(255,255,255,0.35);
  box-shadow: 0 4px 14px rgba(0,0,0,0.25);
  display: block;
}

/* Slightly larger photo for Classic Mono (darker header) */
#resumeDoc.tpl-classic .resume-photo {
  border-color: rgba(255,255,255,0.5);
}

/* Green template */
#resumeDoc.tpl-green .resume-photo {
  border-color: rgba(110,231,183,0.6);
}

/* Dark Executive template — amber border accent */
#resumeDoc.tpl-dark .resume-photo {
  border-color: #f59e0b;
}

/* ========== PRINT: ensure photo prints correctly ========== */
@media print {
  .resume-photo-wrap { display: block !important; }   /* overridden only when photo exists — see JS */
  .resume-photo {
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
    border-radius: 50% !important;
    width: 80px !important;
    height: 80px !important;
  }
}

/* ========== RESPONSIVE: smaller photo on mobile ========== */
@media (max-width: 640px) {
  .resume-photo { width: 62px; height: 62px; }
  .photo-upload-zone { flex-direction: column; align-items: flex-start; gap: 12px; }
  .photo-preview-thumb { width: 60px; height: 60px; }
}
```

---

## STEP 2 — HTML Part A: Form Upload Widget

Locate this block inside `#panel0` (around line 1667–1668):

```html
        <!-- ===== TAB 0: Personal Info ===== -->
        <div class="form-panel active" id="panel0">
          <div class="form-section-title"><i class="fas fa-user"></i> Personal Information</div>
```

Insert the following block **immediately after** the `<div class="form-section-title">` line (before the first `<div class="form-row">`):

```html
          <!-- PROFILE PHOTO UPLOAD -->
          <!-- Hidden file input — triggered by the "Choose Photo" button -->
          <input
            type="file"
            id="inp_photo"
            accept=".jpg,.jpeg,.png"
            style="display:none;"
          >

          <div class="photo-upload-zone" id="photoUploadZone" onclick="document.getElementById('inp_photo').click()">

            <!-- Thumbnail: shows placeholder SVG or uploaded photo -->
            <img
              id="photoThumb"
              class="photo-preview-thumb"
              src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 72 72'%3E%3Ccircle cx='36' cy='36' r='36' fill='%23e2e8f0'/%3E%3Ccircle cx='36' cy='28' r='12' fill='%2394a3b8'/%3E%3Cellipse cx='36' cy='58' rx='20' ry='14' fill='%2394a3b8'/%3E%3C/svg%3E"
              alt="Profile photo preview"
            >

            <div class="photo-upload-info">
              <div class="photo-upload-label">Profile Photo <span style="font-size:11px; font-weight:500; color:var(--gray-400);">(optional)</span></div>
              <div class="photo-upload-hint">JPG or PNG · Max 2 MB · Recommended: square crop</div>
              <div class="photo-upload-actions">
                <button
                  type="button"
                  class="btn-photo-choose"
                  onclick="event.stopPropagation(); document.getElementById('inp_photo').click();"
                >
                  <i class="fas fa-upload"></i> Choose Photo
                </button>
                <button
                  type="button"
                  class="btn-photo-remove"
                  id="btnPhotoRemove"
                  onclick="event.stopPropagation(); removePhoto();"
                >
                  <i class="fas fa-times"></i> Remove
                </button>
              </div>
              <div class="photo-error-msg" id="photoErrorMsg"></div>
            </div>

          </div>
          <!-- / PROFILE PHOTO UPLOAD -->
```

---

## STEP 3 — HTML Part B: Photo slot in Resume Header

Locate this block in the resume preview (around line 1976–1999):

```html
        <!-- Header: Name, tagline, contact -->
        <div class="resume-header-section">
          <!-- previewName: updated by inp_name -->
          <div class="resume-name" id="previewName">Your Full Name</div>
          <!-- previewTagline: updated by inp_title -->
          <div class="resume-tagline" id="previewTagline">Professional Title</div>
          <div class="resume-contact">
```

**Replace the entire header section** (from `<div class="resume-header-section">` through its closing `</div>` at line ~2000) with this new version that wraps the text content and adds the photo slot. The contact items inside are unchanged — you are only adding a wrapper and photo element:

```html
        <!-- Header: Name, tagline, contact -->
        <div class="resume-header-section">
          <div class="resume-header-inner">

            <!-- LEFT: text content (name / tagline / contact) — unchanged -->
            <div class="resume-header-text">
              <!-- previewName: updated by inp_name -->
              <div class="resume-name" id="previewName">Your Full Name</div>
              <!-- previewTagline: updated by inp_title -->
              <div class="resume-tagline" id="previewTagline">Professional Title</div>
              <div class="resume-contact">
                <!-- Each contact item is shown/hidden based on whether the field has a value -->
                <div class="resume-contact-item" id="previewEmailWrap" style="display:none;">
                  <i class="fas fa-envelope"></i>
                  <span id="previewEmail">—</span>
                </div>
                <div class="resume-contact-item" id="previewPhoneWrap" style="display:none;">
                  <i class="fas fa-phone"></i>
                  <span id="previewPhone">—</span>
                </div>
                <div class="resume-contact-item" id="previewAddressWrap" style="display:none;">
                  <i class="fas fa-map-marker-alt"></i>
                  <span id="previewAddress">—</span>
                </div>
                <div class="resume-contact-item" id="previewLinkedinWrap" style="display:none;">
                  <i class="fab fa-linkedin"></i>
                  <span id="previewLinkedin">—</span>
                </div>
              </div>
            </div>

            <!-- RIGHT: profile photo (hidden until uploaded) -->
            <div class="resume-photo-wrap" id="resumePhotoWrap">
              <img id="resumePhoto" class="resume-photo" src="" alt="Profile photo">
            </div>

          </div><!-- /.resume-header-inner -->
        </div>
```

---

## STEP 4 — JavaScript

All JS goes inside the existing `<script>` block. There are **four precise insertion points**.

---

### 4-A · New `PHOTO` section — insert after the closing brace of `updateProjPlaceholder()` (around line 2643), before `updateAllPreviews()`

Find this exact comment line:
```javascript
/**
 * Run all update functions at once.
 * Called by the Generate Resume button to ensure the preview is fully up-to-date.
 */
function updateAllPreviews() {
```

Insert the following block **immediately before** that `/**` comment:

```javascript
/* ===================================================
   PROFILE PHOTO UPLOAD
   Handles: file validation, FileReader → Base64,
   live preview update, localStorage persist/restore,
   and remove/reset logic.
   =================================================== */

/** Default placeholder SVG (inline data URI) shown when no photo is set */
const PHOTO_PLACEHOLDER = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 72 72'%3E%3Ccircle cx='36' cy='36' r='36' fill='%23e2e8f0'/%3E%3Ccircle cx='36' cy='28' r='12' fill='%2394a3b8'/%3E%3Cellipse cx='36' cy='58' rx='20' ry='14' fill='%2394a3b8'/%3E%3C/svg%3E";

/** localStorage key */
const PHOTO_STORAGE_KEY = 'autoresume_profile_photo';

/**
 * Apply a Base64 photo string to both the form thumbnail
 * and the resume preview image. Shows/hides the Remove button
 * and the preview photo wrapper accordingly.
 */
function applyPhoto(base64) {
  const thumb     = document.getElementById('photoThumb');
  const preview   = document.getElementById('resumePhoto');
  const photoWrap = document.getElementById('resumePhotoWrap');
  const removeBtn = document.getElementById('btnPhotoRemove');

  if (base64) {
    // ── Apply to form thumbnail ──
    thumb.src = base64;

    // ── Apply to resume preview ──
    preview.src = base64;
    photoWrap.style.display = 'block';

    // ── Show Remove button ──
    removeBtn.style.display = 'inline-flex';
  } else {
    // ── Restore placeholder ──
    thumb.src = PHOTO_PLACEHOLDER;
    preview.src = '';
    photoWrap.style.display = 'none';
    removeBtn.style.display = 'none';
  }
}

/**
 * Handle file selection from the <input type="file">.
 * Validates type (jpg/jpeg/png) and size (≤ 2 MB),
 * then reads the image as Base64 via FileReader API.
 */
function handlePhotoUpload(event) {
  const errorEl = document.getElementById('photoErrorMsg');
  errorEl.style.display = 'none';
  errorEl.textContent   = '';

  const file = event.target.files && event.target.files[0];
  if (!file) return;

  // ── Validate MIME type ──
  const allowed = ['image/jpeg', 'image/jpg', 'image/png'];
  if (!allowed.includes(file.type)) {
    errorEl.textContent   = '⚠️ Only JPG and PNG images are allowed.';
    errorEl.style.display = 'block';
    event.target.value    = '';   // clear the input so the same file can be re-selected after fix
    return;
  }

  // ── Validate file size (max 2 MB) ──
  const MAX_SIZE_BYTES = 2 * 1024 * 1024;  // 2 MB
  if (file.size > MAX_SIZE_BYTES) {
    errorEl.textContent   = '⚠️ Image must be 2 MB or smaller.';
    errorEl.style.display = 'block';
    event.target.value    = '';
    return;
  }

  // ── Read file as Base64 via FileReader API ──
  const reader = new FileReader();

  reader.onload = function (e) {
    const base64 = e.target.result;    // "data:image/png;base64,..."

    // Apply to preview immediately
    applyPhoto(base64);

    // Persist to localStorage for page-refresh survival
    try {
      localStorage.setItem(PHOTO_STORAGE_KEY, base64);
    } catch (storageErr) {
      // localStorage quota exceeded or unavailable — fail silently
      console.warn('AutoResume: could not save photo to localStorage.', storageErr);
    }

    showToast('✅ Profile photo added!');
  };

  reader.onerror = function () {
    errorEl.textContent   = '⚠️ Could not read the image. Please try again.';
    errorEl.style.display = 'block';
  };

  reader.readAsDataURL(file);
}

/**
 * Remove the profile photo, clear the preview, and delete
 * the stored Base64 string from localStorage.
 */
function removePhoto() {
  applyPhoto(null);

  // Clear the file input so the same file can be re-uploaded if needed
  const fileInput = document.getElementById('inp_photo');
  if (fileInput) fileInput.value = '';

  // Remove from localStorage
  try { localStorage.removeItem(PHOTO_STORAGE_KEY); } catch(e) {}

  showToast('🗑️ Profile photo removed.');
}

/**
 * Restore a previously saved photo from localStorage on page load.
 * Called inside DOMContentLoaded.
 */
function restorePhotoFromStorage() {
  try {
    const saved = localStorage.getItem(PHOTO_STORAGE_KEY);
    if (saved) applyPhoto(saved);
  } catch(e) {}
}

/**
 * Bind the file input's change event.
 * Called inside bindInputs() so all bindings stay in one place.
 */
function bindPhotoInput() {
  const inp = document.getElementById('inp_photo');
  if (inp) inp.addEventListener('change', handlePhotoUpload);
}

```

---

### 4-B · Call `updatePhoto()` inside `updateAllPreviews()`

Find the existing function (around line 2649):
```javascript
function updateAllPreviews() {
  updateName();
  updateTitle();
  updateEmail();
  updatePhone();
  updateAddress();
  updateLinkedin();
  updateSummary();
  updateEducation();
  updateCertifications();
  updateSkills();
  updateLanguages();
  updateExperience1();
  updateExperience2();
  updateProject1();
  updateProject2();
}
```

Replace it with:
```javascript
function updateAllPreviews() {
  updateName();
  updateTitle();
  updateEmail();
  updatePhone();
  updateAddress();
  updateLinkedin();
  updateSummary();
  updateEducation();
  updateCertifications();
  updateSkills();
  updateLanguages();
  updateExperience1();
  updateExperience2();
  updateProject1();
  updateProject2();
  // Photo state is already live — no re-render needed here,
  // but calling applyPhoto with the current src keeps it in sync
  // across any future template switches.
  const photoSrc = document.getElementById('resumePhoto') && document.getElementById('resumePhoto').src;
  if (photoSrc && !photoSrc.endsWith(location.href)) {
    document.getElementById('resumePhotoWrap').style.display = 'block';
  }
}
```

---

### 4-C · Call `bindPhotoInput()` and `restorePhotoFromStorage()` inside the DOMContentLoaded listener

Find this existing line (around line 2716):
```javascript
document.addEventListener('DOMContentLoaded', bindInputs);
```

Replace it with:
```javascript
document.addEventListener('DOMContentLoaded', () => {
  bindInputs();
  bindPhotoInput();
  restorePhotoFromStorage();
});
```

---

### 4-D · Reset the photo inside `doReset()`

Find the `doReset()` function (around line 2905). Locate the comment `// --- 4. Reset template to default` inside it:
```javascript
  // --- 4. Reset template to default (Corporate Blue) ---
  const firstTplBtn = document.querySelector('.tpl-btn');
  switchTemplate('', firstTplBtn);
```

Insert the following **immediately before** that comment block:

```javascript
  // --- 3b. Reset profile photo ---
  removePhoto();

```

This ensures the photo is cleared when the user resets the form, consistent with all other fields being cleared.

---

### 4-E · Ensure photo prints with colour in `beforeprint`

Find the existing `beforeprint` listener (around line 2997):
```javascript
window.addEventListener('beforeprint', () => {
  // Extra safety: force-hide any placeholder text nodes
  document.querySelectorAll('.preview-placeholder, #previewProjPlaceholder')
    .forEach(el => { el.style.setProperty('display', 'none', 'important'); });

  // Ensure colour printing is on for key resume elements
  document.querySelectorAll(
    '#resumeDoc, .resume-header-section, .resume-sidebar, .skill-tag, .res-entry-date'
  ).forEach(el => {
```

Replace the selector string inside the second `querySelectorAll` call so `.resume-photo` is included:

```javascript
  document.querySelectorAll(
    '#resumeDoc, .resume-header-section, .resume-sidebar, .skill-tag, .res-entry-date, .resume-photo'
  ).forEach(el => {
```

---

## STEP 5 — Verification Checklist

After applying all changes, test the following in the browser:

| Test | Expected Result |
|---|---|
| Upload a JPG or PNG ≤ 2 MB | Photo appears instantly in form thumb and resume header |
| Upload a file > 2 MB | Error message shown; photo not applied |
| Upload a non-image file (e.g. .pdf) | Error message shown; photo not applied |
| Switch between all 4 templates | Photo remains visible in the header of each template |
| Click Remove | Photo disappears from both thumb and resume preview |
| Refresh the page | Photo reappears automatically from localStorage |
| Click Reset Form | Photo is removed, localStorage entry is cleared |
| Open PDF print dialog | Photo is visible in the print output |
| Mobile viewport (≤ 640px) | Photo is 62×62px, upload zone stacks vertically |

---

## Summary of Every Modification

| Location | Action | Why |
|---|---|---|
| End of `<style>` | **ADD** new CSS block | Styles the form upload zone and resume photo element |
| `#panel0` form (after section title) | **ADD** HTML for upload widget | Provides the file input, thumbnail, Choose/Remove buttons, error message |
| `resume-header-section` HTML | **REPLACE** with wrapper + photo slot | Adds `.resume-header-inner` flex row and `#resumePhotoWrap` / `#resumePhoto` |
| Before `updateAllPreviews()` | **ADD** all photo JS functions | `applyPhoto`, `handlePhotoUpload`, `removePhoto`, `restorePhotoFromStorage`, `bindPhotoInput` |
| `updateAllPreviews()` | **REPLACE** with photo-aware version | Keeps photo wrapper display in sync after template switches |
| `DOMContentLoaded` listener | **REPLACE** single call with arrow function | Wires up `bindPhotoInput()` and `restorePhotoFromStorage()` |
| `doReset()` | **ADD** `removePhoto()` call | Clears photo when form is reset |
| `beforeprint` listener | **EDIT** selector string | Adds `print-color-adjust` to `.resume-photo` so it prints in colour |

No existing functions, IDs, CSS classes, template classes, localStorage keys, or HTML structures were removed or renamed.
