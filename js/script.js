// Navbar scroll effect for index.html
document.addEventListener('DOMContentLoaded', () => {
    const navbar = document.querySelector('.navbar:not(.navbar-solid)');
    if (navbar) {
        window.addEventListener('scroll', () => {
            if (window.scrollY > 50) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }
        });
    }

    // Form Handling
    const resumeForm = document.getElementById('resumeForm');
    if (resumeForm) {
        resumeForm.addEventListener('submit', function(e) {
            e.preventDefault();

            // Collect form data
            const formData = new FormData(this);
            const resumeData = {};
            
            // Convert FormData to Object
            for (let [key, value] of formData.entries()) {
                if (key.endsWith('[]')) {
                    const cleanKey = key.slice(0, -2);
                    if (!resumeData[cleanKey]) {
                        resumeData[cleanKey] = [];
                    }
                    resumeData[cleanKey].push(value);
                } else {
                    resumeData[key] = value;
                }
            }

            // Save to sessionStorage
            sessionStorage.setItem('resumeData', JSON.stringify(resumeData));

            // Redirect to preview page
            window.location.href = 'preview.html';
        });
    }
});

// Populate Preview Page
function populatePreview() {
    const resumeDataStr = sessionStorage.getItem('resumeData');
    if (!resumeDataStr) return; // Not on preview page or no data

    const data = JSON.parse(resumeDataStr);

    // Populate Headers
    safeSetText('resName', data.fullName || 'Your Name');
    safeSetText('resEmail', data.email || 'email@example.com');
    safeSetText('resPhone', data.phone || '(555) 123-4567');
    safeSetText('resAddress', data.address || 'City, State');
    safeSetText('resSummary', data.summary || '');

    // Populate Education
    if (data.degree && data.degree.length > 0) {
        let eduHTML = '';
        for (let i = 0; i < data.degree.length; i++) {
            if (data.degree[i]) {
                eduHTML += `
                <div class="res-item">
                    <div class="res-item-head">
                        <strong>${data.degree[i]}</strong>
                        <span>${data.gradYear[i] || ''}</span>
                    </div>
                    <div class="res-item-sub">
                        ${data.institution[i] || ''} ${data.grade[i] ? ' - ' + data.grade[i] : ''}
                    </div>
                </div>`;
            }
        }
        document.getElementById('resEducation').innerHTML = eduHTML || '<p>No education details provided.</p>';
    }

    // Populate Skills
    if (data.skills) {
        document.getElementById('resSkills').innerHTML = data.skills;
    }

    // Populate Projects
    if (data.projectTitle && data.projectTitle.length > 0) {
        let projHTML = '';
        for (let i = 0; i < data.projectTitle.length; i++) {
            if (data.projectTitle[i]) {
                projHTML += `
                <div class="res-item">
                    <div class="res-item-head">
                        <strong>${data.projectTitle[i]}</strong>
                    </div>
                    <div class="res-desc">
                        ${data.projectDesc[i] || ''}
                    </div>
                </div>`;
            }
        }
        document.getElementById('resProjects').innerHTML = projHTML || '<p>No projects listed.</p>';
    }

    // Populate Experience
    if (data.jobTitle && data.jobTitle.length > 0) {
        let expHTML = '';
        for (let i = 0; i < data.jobTitle.length; i++) {
            if (data.jobTitle[i]) {
                expHTML += `
                <div class="res-item">
                    <div class="res-item-head">
                        <strong>${data.jobTitle[i]}</strong>
                        <span>${data.jobDuration[i] || ''}</span>
                    </div>
                    <div class="res-item-sub">
                        ${data.company[i] || ''}
                    </div>
                    <div class="res-desc">
                        ${data.jobDuties[i] || ''}
                    </div>
                </div>`;
            }
        }
        document.getElementById('resExperience').innerHTML = expHTML || '<p>No experience listed.</p>';
    }

    // Populate Certifications
    if (data.certifications) {
        document.getElementById('resCertifications').innerHTML = data.certifications;
        document.getElementById('resCertSection').style.display = 'block';
    } else {
        const certSection = document.getElementById('resCertSection');
        if(certSection) certSection.style.display = 'none';
    }
}

function safeSetText(id, text) {
    const el = document.getElementById(id);
    if (el) {
        el.innerText = text;
    }
}

// Download Handlers (Simulated)
function downloadPDF() {
    alert('Simulating PDF Generation... \nIn the actual Python project, reportlab will generate the PDF based on this data.');
}

function downloadWord() {
    alert('Simulating Word Document Generation... \nIn the actual Python project, python-docx will generate the DOCX based on this data.');
}
