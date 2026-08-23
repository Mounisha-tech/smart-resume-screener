// Smart Resume Screener - Frontend Application Logic

const API_BASE = "";
let storedJobs = [];
let storedResumes = [];
let queuedFiles = [];
let currentScreeningResults = [];

// ==========================================
// INITIALIZATION
// ==========================================
document.addEventListener("DOMContentLoaded", () => {
    setupDropzone();
    loadJobs();
    loadResumes();
});

// ==========================================
// TAB NAVIGATION
// ==========================================
function switchTab(tabId) {
    document.querySelectorAll(".tab-content").forEach(el => el.classList.add("hidden"));
    const target = document.getElementById(tabId);
    if (target) target.classList.remove("hidden");

    // Update active tab buttons
    const btnIds = {
        "screen-tab": "tab-btn-screen",
        "candidates-tab": "tab-btn-candidates",
        "jobs-tab": "tab-btn-jobs",
        "docs-tab": "tab-btn-docs"
    };

    Object.keys(btnIds).forEach(id => {
        const btn = document.getElementById(btnIds[id]);
        if (btn) {
            if (id === tabId) {
                btn.className = "px-3.5 py-1.5 rounded-lg text-xs font-semibold bg-indigo-600 text-white shadow transition-all flex items-center gap-2";
            } else {
                btn.className = "px-3.5 py-1.5 rounded-lg text-xs font-semibold text-slate-400 hover:text-white transition-all flex items-center gap-2";
            }
        }
    });

    if (tabId === "candidates-tab") {
        loadResumes();
    } else if (tabId === "jobs-tab") {
        loadJobs();
    }
}

// ==========================================
// TOAST NOTIFICATIONS
// ==========================================
function showToast(message, type = "info") {
    const toast = document.getElementById("toast");
    const content = document.getElementById("toast-content");

    let styles = "bg-slate-900 text-slate-100 border-slate-700";
    let icon = '<i class="fa-solid fa-circle-info text-indigo-400"></i>';

    if (type === "success") {
        styles = "bg-emerald-950/90 text-emerald-100 border-emerald-500/50";
        icon = '<i class="fa-solid fa-circle-check text-emerald-400"></i>';
    } else if (type === "error") {
        styles = "bg-rose-950/90 text-rose-100 border-rose-500/50";
        icon = '<i class="fa-solid fa-triangle-exclamation text-rose-400"></i>';
    } else if (type === "warning") {
        styles = "bg-amber-950/90 text-amber-100 border-amber-500/50";
        icon = '<i class="fa-solid fa-circle-exclamation text-amber-400"></i>';
    }

    content.className = `px-4 py-3 rounded-xl text-xs font-medium shadow-2xl flex items-center gap-2 border ${styles}`;
    content.innerHTML = `${icon} <span>${message}</span>`;

    toast.classList.remove("translate-y-20", "opacity-0", "pointer-events-none");
    setTimeout(() => {
        toast.classList.add("translate-y-20", "opacity-0", "pointer-events-none");
    }, 3500);
}

// ==========================================
// JOBS API & MANAGEMENT
// ==========================================
async function loadJobs() {
    try {
        const res = await fetch(`${API_BASE}/api/jobs`);
        if (!res.ok) throw new Error("Failed to fetch jobs");
        storedJobs = await res.json();
        renderJobSelector();
        renderJobsList();
    } catch (err) {
        console.error("Error loading jobs:", err);
    }
}

function renderJobSelector() {
    const selector = document.getElementById("job-selector");
    const currentVal = selector.value;
    selector.innerHTML = '<option value="">-- Choose a Target Job --</option>';

    storedJobs.forEach(job => {
        const opt = document.createElement("option");
        opt.value = job.id;
        opt.textContent = `${job.title} ${job.department ? `(${job.department})` : ''}`;
        selector.appendChild(opt);
    });

    if (currentVal && storedJobs.some(j => j.id == currentVal)) {
        selector.value = currentVal;
    } else if (storedJobs.length > 0) {
        selector.value = storedJobs[0].id;
    }
    onJobSelectionChange();
}

function onJobSelectionChange() {
    const selector = document.getElementById("job-selector");
    const preview = document.getElementById("selected-job-preview");
    const jobId = selector.value;

    if (!jobId) {
        preview.classList.add("hidden");
        return;
    }

    const job = storedJobs.find(j => j.id == jobId);
    if (!job) return;

    preview.classList.remove("hidden");
    document.getElementById("preview-job-title").textContent = job.title;
    document.getElementById("preview-job-dept").textContent = job.department || "Engineering";
    document.getElementById("preview-job-desc").textContent = job.raw_text;

    const skillsContainer = document.getElementById("preview-job-skills");
    skillsContainer.innerHTML = "";
    if (job.required_skills && job.required_skills.length > 0) {
        job.required_skills.forEach(skill => {
            const badge = document.createElement("span");
            badge.className = "px-2 py-0.5 rounded bg-indigo-500/10 text-indigo-300 text-[10px] font-medium border border-indigo-500/20";
            badge.textContent = skill;
            skillsContainer.appendChild(badge);
        });
    }
}

function renderJobsList() {
    const container = document.getElementById("jobs-list-container");
    if (!container) return;

    if (storedJobs.length === 0) {
        container.innerHTML = `
            <div class="text-center p-8 bg-slate-900/50 rounded-xl border border-slate-800 text-slate-500 text-xs">
                No job postings created yet. Use the form on the left to add a new job.
            </div>
        `;
        return;
    }

    container.innerHTML = storedJobs.map(job => `
        <div class="p-4 rounded-xl bg-slate-900 border border-slate-800 space-y-2 hover:border-slate-700 transition-colors">
            <div class="flex justify-between items-start">
                <div>
                    <h3 class="font-bold text-white text-sm">${job.title}</h3>
                    <p class="text-xs text-indigo-400 font-medium">${job.department || "General"} • ${job.min_experience_years ? `${job.min_experience_years}+ Yrs Exp` : 'Experience Flexible'}</p>
                </div>
                <button onclick="deleteJob(${job.id})" class="text-slate-500 hover:text-rose-400 text-xs p-1">
                    <i class="fa-solid fa-trash"></i>
                </button>
            </div>
            <p class="text-xs text-slate-400 line-clamp-2 leading-relaxed">${job.raw_text}</p>
            <div class="flex flex-wrap gap-1 pt-1">
                ${(job.required_skills || []).map(s => `
                    <span class="px-2 py-0.5 rounded bg-slate-800 text-slate-300 text-[10px]">${s}</span>
                `).join('')}
            </div>
        </div>
    `).join('');
}

async function createNewJob() {
    const title = document.getElementById("job-title-input").value.trim();
    const department = document.getElementById("job-dept-input").value.trim();
    const skillsRaw = document.getElementById("job-skills-input").value.trim();
    const expYears = document.getElementById("job-exp-input").value.trim();
    const rawText = document.getElementById("job-text-input").value.trim();

    if (!title || !rawText) {
        showToast("Job Title and Job Description text are required!", "warning");
        return;
    }

    const skills = skillsRaw ? skillsRaw.split(",").map(s => s.trim()).filter(Boolean) : [];
    const min_experience_years = expYears ? parseFloat(expYears) : null;

    try {
        const res = await fetch(`${API_BASE}/api/jobs`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                title,
                department,
                required_skills: skills,
                min_experience_years,
                raw_text: rawText
            })
        });

        if (!res.ok) throw new Error("Failed to create job");
        
        showToast("Job Description successfully created!", "success");
        document.getElementById("job-title-input").value = "";
        document.getElementById("job-dept-input").value = "";
        document.getElementById("job-skills-input").value = "";
        document.getElementById("job-exp-input").value = "";
        document.getElementById("job-text-input").value = "";
        
        await loadJobs();
    } catch (err) {
        showToast(err.message, "error");
    }
}

async function deleteJob(jobId) {
    if (!confirm("Are you sure you want to delete this job description?")) return;
    try {
        const res = await fetch(`${API_BASE}/api/jobs/${jobId}`, { method: "DELETE" });
        if (!res.ok) throw new Error("Failed to delete job");
        showToast("Job deleted", "info");
        await loadJobs();
    } catch (err) {
        showToast(err.message, "error");
    }
}

// ==========================================
// RESUMES API & DRAG-AND-DROP UPLOADS
// ==========================================
function setupDropzone() {
    const dropzone = document.getElementById("dropzone");
    const fileInput = document.getElementById("file-input");

    dropzone.addEventListener("click", () => fileInput.click());

    dropzone.addEventListener("dragover", (e) => {
        e.preventDefault();
        dropzone.classList.add("dragover");
    });

    dropzone.addEventListener("dragleave", () => {
        dropzone.classList.remove("dragover");
    });

    dropzone.addEventListener("drop", (e) => {
        e.preventDefault();
        dropzone.classList.remove("dragover");
        if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
            handleSelectedFiles(e.dataTransfer.files);
        }
    });

    fileInput.addEventListener("change", (e) => {
        if (e.target.files && e.target.files.length > 0) {
            handleSelectedFiles(e.target.files);
        }
    });
}

function handleSelectedFiles(files) {
    for (let file of files) {
        const ext = file.name.split('.').pop().toLowerCase();
        if (ext === "pdf" || ext === "txt") {
            queuedFiles.push(file);
        } else {
            showToast(`File '${file.name}' ignored. Only PDF and TXT are accepted.`, "warning");
        }
    }
    renderUploadQueue();
}

function renderUploadQueue() {
    const container = document.getElementById("upload-queue-container");
    const list = document.getElementById("upload-queue-list");
    const count = document.getElementById("queue-count");

    if (queuedFiles.length === 0) {
        container.classList.add("hidden");
        return;
    }

    container.classList.remove("hidden");
    count.textContent = queuedFiles.length;

    list.innerHTML = queuedFiles.map((file, idx) => `
        <div class="flex items-center justify-between p-2 rounded-lg bg-slate-900 border border-slate-800 text-xs">
            <div class="flex items-center gap-2 truncate">
                <i class="fa-solid ${file.name.endsWith('.pdf') ? 'fa-file-pdf text-rose-400' : 'fa-file-lines text-indigo-400'}"></i>
                <span class="truncate text-slate-300">${file.name}</span>
                <span class="text-[10px] text-slate-500">(${(file.size / 1024).toFixed(1)} KB)</span>
            </div>
            <button onclick="removeQueuedFile(${idx})" class="text-slate-500 hover:text-rose-400">
                <i class="fa-solid fa-xmark"></i>
            </button>
        </div>
    `).join('');
}

function removeQueuedFile(idx) {
    queuedFiles.splice(idx, 1);
    renderUploadQueue();
}

function clearUploadQueue() {
    queuedFiles = [];
    document.getElementById("file-input").value = "";
    renderUploadQueue();
}

async function uploadQueuedFiles() {
    if (queuedFiles.length === 0) return;

    const btn = document.getElementById("upload-btn");
    btn.disabled = true;
    btn.innerHTML = `<i class="fa-solid fa-spinner animate-spin"></i> Parsing & Extracting Data...`;

    const formData = new FormData();
    queuedFiles.forEach(file => {
        formData.append("files", file);
    });

    try {
        const res = await fetch(`${API_BASE}/api/resumes/upload`, {
            method: "POST",
            body: formData
        });

        if (!res.ok) {
            const errData = await res.json();
            throw new Error(errData.detail || "Upload failed");
        }

        const data = await res.json();
        showToast(`Successfully processed and stored ${data.length} candidate resume(s)!`, "success");
        clearUploadQueue();
        await loadResumes();
    } catch (err) {
        showToast(err.message, "error");
    } finally {
        btn.disabled = false;
        btn.innerHTML = `<i class="fa-solid fa-upload"></i> Process & Save to Database`;
    }
}

async function loadResumes() {
    try {
        const res = await fetch(`${API_BASE}/api/resumes`);
        if (!res.ok) throw new Error("Failed to fetch resumes");
        storedResumes = await res.json();

        // Update nav badge
        const navCount = document.getElementById("nav-candidate-count");
        if (navCount) navCount.textContent = storedResumes.length;

        renderCandidateTable(storedResumes);
    } catch (err) {
        console.error("Error loading resumes:", err);
    }
}

function renderCandidateTable(resumes) {
    const tbody = document.getElementById("candidates-table-body");
    if (!tbody) return;

    if (resumes.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="6" class="p-8 text-center text-slate-500">
                    No candidates found in database. Upload resumes to populate this pool.
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = resumes.map(r => `
        <tr class="hover:bg-slate-900/50 transition-colors">
            <td class="p-3">
                <div class="font-bold text-white text-xs">${r.candidate_name || "Unknown Candidate"}</div>
                <div class="text-[11px] text-slate-500">${r.experience_summary ? r.experience_summary.slice(0, 50) + '...' : ''}</div>
            </td>
            <td class="p-3 text-slate-400">
                <div>${r.email || "No email"}</div>
                <div class="text-[10px] text-slate-500">${r.phone || ""}</div>
            </td>
            <td class="p-3">
                <span class="px-2 py-0.5 rounded bg-indigo-500/10 text-indigo-300 font-medium text-[11px] border border-indigo-500/20">
                    ${r.experience_years ? `${r.experience_years} Yrs` : "N/A"}
                </span>
            </td>
            <td class="p-3">
                <div class="flex flex-wrap gap-1 max-w-xs">
                    ${(r.skills || []).slice(0, 4).map(s => `
                        <span class="px-1.5 py-0.5 rounded bg-slate-800 text-slate-300 text-[10px]">${s}</span>
                    `).join('')}
                    ${(r.skills || []).length > 4 ? `<span class="text-[10px] text-slate-500 self-center">+${r.skills.length - 4} more</span>` : ''}
                </div>
            </td>
            <td class="p-3 text-slate-400 text-[11px]">
                <i class="fa-solid ${r.file_type === 'pdf' ? 'fa-file-pdf text-rose-400' : 'fa-file-lines text-indigo-400'} mr-1"></i>
                ${r.filename}
            </td>
            <td class="p-3 text-right">
                <div class="flex items-center justify-end gap-2">
                    <button onclick="viewResumeDetails(${r.id})" class="text-xs text-indigo-400 hover:text-indigo-300 p-1" title="View Details">
                        <i class="fa-solid fa-eye"></i>
                    </button>
                    <button onclick="deleteResume(${r.id})" class="text-xs text-slate-500 hover:text-rose-400 p-1" title="Delete">
                        <i class="fa-solid fa-trash"></i>
                    </button>
                </div>
            </td>
        </tr>
    `).join('');
}

function filterCandidateTable() {
    const query = document.getElementById("candidate-search").value.toLowerCase();
    const filtered = storedResumes.filter(r => {
        const name = (r.candidate_name || "").toLowerCase();
        const skills = (r.skills || []).join(" ").toLowerCase();
        return name.includes(query) || skills.includes(query);
    });
    renderCandidateTable(filtered);
}

async function viewResumeDetails(resumeId) {
    try {
        const res = await fetch(`${API_BASE}/api/resumes/${resumeId}`);
        if (!res.ok) throw new Error("Could not load resume details");
        const data = await res.json();

        document.getElementById("modal-candidate-name").textContent = data.candidate_name || "Candidate Profile";
        document.getElementById("modal-filename").textContent = `${data.filename} • ${data.experience_years || 'N/A'} Years Experience`;
        
        const skillsEl = document.getElementById("modal-skills");
        skillsEl.innerHTML = (data.skills || []).map(s => `
            <span class="px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-300 text-[11px] border border-indigo-500/30">${s}</span>
        `).join('');

        document.getElementById("modal-raw-text").textContent = data.raw_text;
        
        const modal = document.getElementById("resume-modal");
        modal.classList.remove("hidden");
        modal.classList.add("flex");
    } catch (err) {
        showToast(err.message, "error");
    }
}

function closeResumeModal() {
    const modal = document.getElementById("resume-modal");
    modal.classList.add("hidden");
    modal.classList.remove("flex");
}

async function deleteResume(id) {
    if (!confirm("Are you sure you want to delete this candidate?")) return;
    try {
        const res = await fetch(`${API_BASE}/api/resumes/${id}`, { method: "DELETE" });
        if (!res.ok) throw new Error("Failed to delete resume");
        showToast("Resume deleted", "info");
        await loadResumes();
    } catch (err) {
        showToast(err.message, "error");
    }
}

async function clearAllCandidates() {
    if (!confirm("Are you sure you want to delete ALL resumes from the database?")) return;
    try {
        const res = await fetch(`${API_BASE}/api/resumes`, { method: "DELETE" });
        if (!res.ok) throw new Error("Failed to clear database");
        showToast("Database cleared", "info");
        await loadResumes();
    } catch (err) {
        showToast(err.message, "error");
    }
}

// ==========================================
// AI SCREENING EXECUTION & SCORING
// ==========================================
function onThresholdChange(val) {
    document.getElementById("score-threshold-val").textContent = parseFloat(val).toFixed(1);
    if (currentScreeningResults.length > 0) {
        renderScreeningResults();
    }
}

async function triggerScreening() {
    const jobId = document.getElementById("job-selector").value;
    if (!jobId) {
        showToast("Please select a target Job Description first!", "warning");
        return;
    }

    if (storedResumes.length === 0) {
        showToast("No candidate resumes in database. Upload resumes or click 'Load Sample Data' first.", "warning");
        return;
    }

    const minScore = parseFloat(document.getElementById("score-threshold-slider").value) || 1.0;
    const btn = document.getElementById("screen-action-btn");
    const emptyState = document.getElementById("results-empty-state");
    const loadingState = document.getElementById("results-loading-state");
    const resultsList = document.getElementById("results-list");

    // UI Loading State
    btn.disabled = true;
    emptyState.classList.add("hidden");
    resultsList.classList.add("hidden");
    loadingState.classList.remove("hidden");

    try {
        const res = await fetch(`${API_BASE}/api/screen`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                job_id: parseInt(jobId),
                min_score: minScore
            })
        });

        if (!res.ok) {
            const errData = await res.json();
            throw new Error(errData.detail || "Screening failed");
        }

        const data = await res.json();
        currentScreeningResults = data.results || [];
        
        renderScreeningMetrics(data);
        renderScreeningResults();
        showToast(`AI Screening completed for ${data.total_screened} candidate(s)!`, "success");
    } catch (err) {
        showToast(err.message, "error");
        emptyState.classList.remove("hidden");
    } finally {
        btn.disabled = false;
        loadingState.classList.add("hidden");
    }
}

function renderScreeningMetrics(data) {
    const minScore = parseFloat(document.getElementById("score-threshold-slider").value) || 1.0;
    const shortlisted = currentScreeningResults.filter(r => r.match_score >= minScore);

    document.getElementById("metric-total-screened").textContent = currentScreeningResults.length;
    document.getElementById("metric-shortlisted").textContent = shortlisted.length;

    if (currentScreeningResults.length > 0) {
        const topScore = Math.max(...currentScreeningResults.map(r => r.match_score));
        const avgScore = (currentScreeningResults.reduce((acc, r) => acc + r.match_score, 0) / currentScreeningResults.length);

        document.getElementById("metric-top-score").textContent = `${topScore.toFixed(1)}/10`;
        document.getElementById("metric-avg-score").textContent = `${avgScore.toFixed(1)}/10`;
    }
}

function renderScreeningResults() {
    const resultsList = document.getElementById("results-list");
    const emptyState = document.getElementById("results-empty-state");
    const minScore = parseFloat(document.getElementById("score-threshold-slider").value) || 1.0;

    const filtered = currentScreeningResults.filter(r => r.match_score >= minScore);

    if (filtered.length === 0) {
        resultsList.classList.add("hidden");
        emptyState.classList.remove("hidden");
        return;
    }

    emptyState.classList.add("hidden");
    resultsList.classList.remove("hidden");

    resultsList.innerHTML = filtered.map((c, index) => {
        // Fit level color themes
        let badgeClass = "score-strong";
        let fitText = "Strong Match";
        if (c.match_score < 5.0) {
            badgeClass = "score-low";
            fitText = "Low Fit";
        } else if (c.match_score < 8.0) {
            badgeClass = "score-moderate";
            fitText = "Moderate Fit";
        }

        return `
            <div class="glass-card rounded-2xl p-5 border border-slate-800 space-y-4 hover:border-slate-700 transition-all">
                <!-- Header: Rank, Candidate Name, Fit Badge, Score -->
                <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-800">
                    <div class="flex items-center gap-3">
                        <div class="w-8 h-8 rounded-xl bg-slate-900 border border-slate-700 flex items-center justify-center font-bold text-xs text-indigo-400">
                            #${index + 1}
                        </div>
                        <div>
                            <div class="flex items-center gap-2">
                                <h4 class="font-bold text-white text-sm">${c.candidate_name || c.filename}</h4>
                                <span class="text-[10px] px-2 py-0.5 rounded-full font-bold uppercase tracking-wider border ${badgeClass}">
                                    ${fitText}
                                </span>
                            </div>
                            <p class="text-xs text-slate-400 mt-0.5">
                                <i class="fa-solid fa-file-lines text-slate-500 mr-1"></i> ${c.filename} • ${c.experience_years ? `${c.experience_years} Years Exp` : 'Experience Unspecified'}
                            </p>
                        </div>
                    </div>

                    <!-- Score Card -->
                    <div class="flex items-center gap-3 self-end sm:self-auto">
                        <div class="text-right">
                            <div class="text-xl font-black ${c.match_score >= 8.0 ? 'text-emerald-400' : c.match_score >= 5.0 ? 'text-amber-400' : 'text-rose-400'}">
                                ${c.match_score.toFixed(1)} <span class="text-xs text-slate-500 font-normal">/ 10</span>
                            </div>
                            <div class="text-[10px] text-slate-500">Overall Fit Score</div>
                        </div>
                    </div>
                </div>

                <!-- AI Justification Box -->
                <div class="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800 text-xs space-y-2.5">
                    <div class="flex items-center gap-1.5 text-indigo-400 font-bold text-[11px] uppercase tracking-wider">
                        <i class="fa-solid fa-quote-left text-xs"></i> AI Justification & Hiring Verdict
                    </div>
                    <p class="text-slate-300 leading-relaxed text-xs italic">
                        "${c.justification}"
                    </p>
                </div>

                <!-- Strengths and Missing Skills Grid -->
                <div class="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
                    <!-- Key Strengths -->
                    <div class="p-3 rounded-xl bg-emerald-950/20 border border-emerald-500/20 space-y-1.5">
                        <div class="font-bold text-emerald-300 flex items-center gap-1.5 text-[11px]">
                            <i class="fa-solid fa-circle-check"></i> Matching Strengths
                        </div>
                        <ul class="space-y-1 text-slate-300 text-[11px] list-disc list-inside">
                            ${(c.strengths || []).map(s => `<li>${s}</li>`).join('')}
                        </ul>
                    </div>

                    <!-- Identified Gaps -->
                    <div class="p-3 rounded-xl bg-rose-950/20 border border-rose-500/20 space-y-1.5">
                        <div class="font-bold text-rose-300 flex items-center gap-1.5 text-[11px]">
                            <i class="fa-solid fa-circle-exclamation"></i> Missing Skills & Gaps
                        </div>
                        <ul class="space-y-1 text-slate-300 text-[11px] list-disc list-inside">
                            ${(c.missing_skills || []).map(m => `<li>${m}</li>`).join('')}
                        </ul>
                    </div>
                </div>

                <!-- Skills Pills Footer -->
                <div class="flex flex-wrap items-center gap-1.5 pt-1 text-xs">
                    <span class="text-slate-500 text-[11px] font-medium mr-1">Skills:</span>
                    ${(c.skills || []).map(s => `
                        <span class="px-2 py-0.5 rounded-md bg-slate-900 border border-slate-800 text-slate-300 text-[10px]">${s}</span>
                    `).join('')}
                </div>
            </div>
        `;
    }).join('');
}

// ==========================================
// SAMPLE DATA SEEDING (FOR 1-CLICK DEMO)
// ==========================================
async function seedSampleData() {
    showToast("Seeding sample jobs and candidate resumes...", "info");

    try {
        // 1. Seed Sample Job Description
        const jobPayload = {
            title: "Senior Backend Engineer (Python & FastAPI)",
            department: "Core Engineering",
            required_skills: ["Python", "FastAPI", "PostgreSQL", "Docker", "Redis", "Microservices", "REST API"],
            min_experience_years: 4.0,
            raw_text: `We are looking for a Senior Backend Engineer to build scalable microservices and APIs.
Responsibilities:
- Design, build, and maintain high-performance RESTful APIs using Python, FastAPI, and SQLAlchemy.
- Architect and optimize PostgreSQL databases, query execution, and caching layers (Redis).
- Containerize and deploy services using Docker and CI/CD pipelines.
- Collaborate with frontend engineers to integrate cleanly with web applications.
Requirements:
- 4+ years of backend software development experience.
- Strong proficiency in Python and FastAPI / Django.
- Experience with relational databases (PostgreSQL), Docker, and REST API design.
- Nice to have: Kubernetes, AWS, GraphQL, Distributed Systems.`
        };

        await fetch(`${API_BASE}/api/jobs`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(jobPayload)
        });

        // 2. Also seed a Frontend job description for variety
        const frontendJobPayload = {
            title: "Frontend Developer (React & TypeScript)",
            department: "Web Experience",
            required_skills: ["React", "TypeScript", "Tailwind CSS", "Next.js", "JavaScript", "HTML5", "CSS3", "REST API"],
            min_experience_years: 2.5,
            raw_text: `We are seeking a talented Frontend Developer proficient in React, TypeScript, and modern UI libraries.
Requirements:
- 2.5+ years experience building interactive web applications with React and TypeScript.
- Solid grasp of state management, responsive CSS with Tailwind CSS, and REST API integration.
- Passion for UX/UI details, accessibility, and clean frontend architecture.`
        };

        await fetch(`${API_BASE}/api/jobs`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(frontendJobPayload)
        });

        // 3. Upload Sample Candidate Resumes (Simulated via text upload)
        const sampleResumes = [
            {
                name: "alex_turner_senior_backend.txt",
                content: `Alex Turner
Email: alex.turner@example.com | Phone: (555) 234-5678 | San Francisco, CA
GitHub: github.com/alexturner | LinkedIn: linkedin.com/in/alexturner

PROFESSIONAL SUMMARY
Senior Software Engineer with 5.5+ years of experience specializing in high-throughput backend services, distributed systems, and REST APIs using Python, FastAPI, and PostgreSQL. Proven track record of scaling microservices serving 10M+ daily requests.

TECHNICAL SKILLS
Languages & Frameworks: Python, FastAPI, Flask, Django, SQL, Bash
Databases & Caching: PostgreSQL, Redis, MySQL, MongoDB
DevOps & Cloud: Docker, Kubernetes, AWS (S3, EC2), CI/CD, Git, Linux
Architecture: REST API, Microservices, System Design, Unit Testing, TDD

EXPERIENCE
Lead Backend Engineer | CloudScale Tech (2021 - Present)
- Designed and maintained 15+ microservices with FastAPI and PostgreSQL handling 2,000 req/sec.
- Optimized query execution plans and Redis caching, reducing p99 API latency by 45%.
- Implemented automated CI/CD pipelines with Docker and GitHub Actions.

Software Engineer | Nexus Solutions (2018 - 2021)
- Developed backend REST endpoints using Python and Flask.
- Integrated third-party payment gateways and webhook handling.

EDUCATION
B.S. in Computer Science | University of California, Berkeley (2018)`
            },
            {
                name: "priya_patel_frontend_dev.txt",
                content: `Priya Patel
Email: priya.patel@example.com | Phone: (555) 876-5432 | Austin, TX
Portfolio: priyapatel.dev | GitHub: github.com/priyapatel

PROFESSIONAL SUMMARY
Creative and detail-oriented Frontend Developer with 3.5 years of experience building modern, accessible, and responsive user interfaces with React, TypeScript, Tailwind CSS, and Next.js.

TECHNICAL SKILLS
Frontend: React, TypeScript, JavaScript (ES6+), Next.js, HTML5, CSS3, Tailwind CSS, Redux
Tools & Workflows: Git, Webpack, Vite, Figma, Jest, REST API Integration, Agile

EXPERIENCE
Frontend Developer | PixelCraft Studio (2021 - Present)
- Built interactive customer dashboards and analytics portals with React and TypeScript.
- Implemented sleek, mobile-first design systems using Tailwind CSS and CSS Modules.
- Collaborated with backend team to consume RESTful APIs and handle asynchronous states.

Junior Web Developer | InnovateX (2020 - 2021)
- Developed client websites using modern HTML5, CSS3, JavaScript, and React.

EDUCATION
B.S. in Software Engineering | University of Texas at Austin (2020)`
            },
            {
                name: "jordan_lee_junior_data_scientist.txt",
                content: `Jordan Lee
Email: jordan.lee@example.com | Phone: (555) 432-1098 | Seattle, WA
GitHub: github.com/jordanlee | Kaggle: kaggle.com/jordanlee

PROFESSIONAL SUMMARY
Aspiring Data Scientist and ML Practitioner with 1.5 years of experience in statistical data analysis, Python scripting, machine learning modeling, and data visualization.

TECHNICAL SKILLS
Core Skills: Python, Pandas, NumPy, Scikit-Learn, PyTorch, SQL, Machine Learning
Visualization & Tools: Matplotlib, Seaborn, Jupyter Notebooks, Git, Linux

EXPERIENCE
Junior Data Scientist | DataSphere Analytics (2023 - Present)
- Cleaned and preprocessed structured and tabular datasets using Python and Pandas.
- Built predictive regression and classification models using Scikit-Learn.
- Generated exploratory data visualization dashboards for cross-functional stakeholders.

Data Science Intern | Apex Metrics (2022 - 2023)
- Conducted exploratory data analysis and feature engineering on customer churn datasets.

EDUCATION
B.S. in Data Science & Statistics | University of Washington (2023)`
            }
        ];

        // Send each sample resume to the upload endpoint
        const formData = new FormData();
        sampleResumes.forEach(sample => {
            const blob = new Blob([sample.content], { type: "text/plain" });
            formData.append("files", blob, sample.name);
        });

        await fetch(`${API_BASE}/api/resumes/upload`, {
            method: "POST",
            body: formData
        });

        showToast("Sample data loaded successfully! You can now run the AI Screener.", "success");
        await loadJobs();
        await loadResumes();
    } catch (err) {
        showToast(err.message, "error");
    }
}
