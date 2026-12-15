(() => {
  const PRIORITY_WEIGHT = { high: 3, medium: 2, low: 1 };

  const state = {
    tasks: [],
    stats: { total: 0, completed: 0, incomplete: 0, overdue: 0 },
    storage: "sqlite",
    filter: "all",
    priorityFilter: "all",
    sortBy: "newest",
    search: "",
    pendingDeleteTask: null,
  };

  // Elements
  const storageLabel = document.getElementById("storage-label");
  const addForm = document.getElementById("add-task-form");
  const titleInput = document.getElementById("task-title");
  const priorityInput = document.getElementById("task-priority");
  const dueDateInput = document.getElementById("task-due-date");
  const categoryInput = document.getElementById("task-category");
  const descInput = document.getElementById("task-description");
  const titleCounter = document.getElementById("title-counter");
  const descCounter = document.getElementById("desc-counter");
  const formError = document.getElementById("form-error");
  const addSubmitBtn = document.getElementById("add-submit-btn");

  const taskListEl = document.getElementById("task-list");
  const emptyStateEl = document.getElementById("empty-state");
  const emptyTitleEl = document.getElementById("empty-title");
  const emptySubtitleEl = document.getElementById("empty-subtitle");
  const searchInput = document.getElementById("search-input");
  const priorityFilterEl = document.getElementById("priority-filter");
  const sortSelectEl = document.getElementById("sort-select");
  const filterTabs = document.querySelectorAll(".filter-tab");

  const markAllBtn = document.getElementById("mark-all-btn");
  const clearCompletedBtn = document.getElementById("clear-completed-btn");
  const exportBtn = document.getElementById("export-btn");
  const importBtn = document.getElementById("import-btn");
  const importFileInput = document.getElementById("import-file-input");

  const statTotal = document.getElementById("stat-total");
  const statIncomplete = document.getElementById("stat-incomplete");
  const statOverduePill = document.getElementById("stat-overdue-pill");
  const statCompleted = document.getElementById("stat-completed");
  const statPercent = document.getElementById("stat-percent");
  const progressFill = document.getElementById("progress-fill");
  const progressRole = document.getElementById("progress-bar-role");
  const tabCountAll = document.getElementById("tab-count-all");
  const tabCountActive = document.getElementById("tab-count-active");
  const tabCountCompleted = document.getElementById("tab-count-completed");

  const editModal = document.getElementById("edit-modal");
  const editForm = document.getElementById("edit-task-form");
  const editModalIdLabel = document.getElementById("edit-modal-id");
  const editIdInput = document.getElementById("edit-task-id");
  const editTitleInput = document.getElementById("edit-task-title");
  const editPriorityInput = document.getElementById("edit-task-priority");
  const editDueDateInput = document.getElementById("edit-task-due-date");
  const editCategoryInput = document.getElementById("edit-task-category");
  const editDescInput = document.getElementById("edit-task-description");
  const editTitleCounter = document.getElementById("edit-title-counter");
  const editDescCounter = document.getElementById("edit-desc-counter");
  const editFormError = document.getElementById("edit-form-error");
  const editCloseBtn = document.getElementById("edit-close-btn");
  const editCancelBtn = document.getElementById("edit-cancel-btn");
  const editSaveBtn = document.getElementById("edit-save-btn");

  const deleteModal = document.getElementById("delete-modal");
  const deleteModalMessage = document.getElementById("delete-modal-message");
  const deleteCloseBtn = document.getElementById("delete-close-btn");
  const deleteCancelBtn = document.getElementById("delete-cancel-btn");
  const deleteConfirmBtn = document.getElementById("delete-confirm-btn");

  const themeToggle = document.getElementById("theme-toggle");
  const sunIcon = document.getElementById("theme-icon-sun");
  const moonIcon = document.getElementById("theme-icon-moon");
  const toastContainer = document.getElementById("toast-container");

  // Theme management
  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    if (theme === "dark") {
      sunIcon.classList.add("hidden");
      moonIcon.classList.remove("hidden");
    } else {
      sunIcon.classList.remove("hidden");
      moonIcon.classList.add("hidden");
    }
    try {
      localStorage.setItem("todo_ui_theme", theme);
    } catch {
      // Ignore storage failures
    }
  }

  function initTheme() {
    let saved = "light";
    try {
      const stored = localStorage.getItem("todo_ui_theme");
      if (stored === "dark" || stored === "light") {
        saved = stored;
      }
    } catch {
      // Default to light
    }
    applyTheme(saved);
  }

  themeToggle.addEventListener("click", () => {
    const current = document.documentElement.getAttribute("data-theme");
    applyTheme(current === "dark" ? "light" : "dark");
  });

  // Helpers
  function todayIso() {
    const now = new Date();
    const y = now.getFullYear();
    const m = String(now.getMonth() + 1).padStart(2, "0");
    const d = String(now.getDate()).padStart(2, "0");
    return `${y}-${m}-${d}`;
  }

  function updateCounter(input, counterEl, max) {
    const len = input.value.length;
    counterEl.textContent = `${len} / ${max}`;
    counterEl.classList.toggle("near-limit", len >= Math.floor(max * 0.85));
  }

  function showInlineError(el, message) {
    el.textContent = message;
    el.classList.remove("hidden");
  }

  function clearInlineError(el) {
    el.textContent = "";
    el.classList.add("hidden");
  }

  function showToast(message, type = "success", undoCallback = null) {
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;

    const textSpan = document.createElement("span");
    textSpan.textContent = message;
    toast.appendChild(textSpan);

    let removed = false;
    const removeToast = () => {
      if (!removed) {
        removed = true;
        toast.remove();
      }
    };

    if (typeof undoCallback === "function") {
      const undoBtn = document.createElement("button");
      undoBtn.type = "button";
      undoBtn.className = "toast-undo-btn";
      undoBtn.textContent = "Undo";
      undoBtn.addEventListener("click", async () => {
        removeToast();
        await undoCallback();
      });
      toast.appendChild(undoBtn);
    }

    toastContainer.appendChild(toast);
    setTimeout(removeToast, undoCallback ? 5000 : 3000);
  }

  async function apiRequest(url, options = {}) {
    const response = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(data.error || `Request failed (${response.status})`);
    }
    return data;
  }

  // Rendering
  function renderStats() {
    const { total, completed, incomplete, overdue = 0 } = state.stats;
    const pct = total === 0 ? 0 : Math.round((completed / total) * 100);

    storageLabel.textContent =
      state.storage === "sqlite" ? "SQLite Persistent" : "In-Memory Session";

    statTotal.textContent = String(total);
    statIncomplete.textContent = String(incomplete);
    statCompleted.textContent = String(completed);
    statPercent.textContent = `${pct}%`;
    progressFill.style.width = `${pct}%`;
    progressRole.setAttribute("aria-valuenow", String(pct));

    if (overdue > 0) {
      statOverduePill.textContent = `${overdue} overdue`;
      statOverduePill.classList.remove("hidden");
    } else {
      statOverduePill.classList.add("hidden");
    }

    tabCountAll.textContent = String(total);
    tabCountActive.textContent = String(incomplete);
    tabCountCompleted.textContent = String(completed);

    markAllBtn.disabled = incomplete === 0;
    clearCompletedBtn.disabled = completed === 0;
    exportBtn.disabled = total === 0;
  }

  function getFilteredAndSortedTasks() {
    const query = state.search.trim().toLowerCase();
    const filtered = state.tasks.filter((task) => {
      if (state.filter === "active" && task.completed) return false;
      if (state.filter === "completed" && !task.completed) return false;
      if (state.priorityFilter !== "all" && task.priority !== state.priorityFilter) {
        return false;
      }

      if (!query) return true;
      const idMatch = `#${task.id}`.includes(query) || String(task.id) === query;
      const titleMatch = task.title.toLowerCase().includes(query);
      const descMatch = task.description.toLowerCase().includes(query);
      const catMatch = (task.category || "").toLowerCase().includes(query);
      return idMatch || titleMatch || descMatch || catMatch;
    });

    filtered.sort((a, b) => {
      if (state.sortBy === "newest") {
        return b.id - a.id;
      }
      if (state.sortBy === "priority") {
        const diff = (PRIORITY_WEIGHT[b.priority] || 2) - (PRIORITY_WEIGHT[a.priority] || 2);
        return diff !== 0 ? diff : b.id - a.id;
      }
      if (state.sortBy === "due") {
        if (a.due_date && b.due_date) {
          return a.due_date.localeCompare(b.due_date) || a.id - b.id;
        }
        if (a.due_date) return -1;
        if (b.due_date) return 1;
        return a.id - b.id;
      }
      return a.id - b.id;
    });

    return filtered;
  }

  function createSvgCheck() {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("fill", "none");
    svg.setAttribute("stroke", "currentColor");
    svg.setAttribute("stroke-width", "3");
    svg.setAttribute("stroke-linecap", "round");
    svg.setAttribute("stroke-linejoin", "round");
    const polyline = document.createElementNS("http://www.w3.org/2000/svg", "polyline");
    polyline.setAttribute("points", "20 6 9 17 4 12");
    svg.appendChild(polyline);
    return svg;
  }

  function createTaskCard(task, today) {
    const isOverdue = Boolean(!task.completed && task.due_date && task.due_date < today);
    const isDueToday = Boolean(!task.completed && task.due_date && task.due_date === today);

    const card = document.createElement("article");
    card.className = `task-card${task.completed ? " is-completed" : ""}${isOverdue ? " is-overdue" : ""}`;
    card.dataset.taskId = String(task.id);

    const checkBtn = document.createElement("button");
    checkBtn.type = "button";
    checkBtn.className = `check-btn${task.completed ? " checked" : ""}`;
    checkBtn.setAttribute(
      "aria-label",
      task.completed
        ? `Mark task #${task.id} as incomplete`
        : `Mark task #${task.id} as complete`
    );
    checkBtn.title = task.completed ? "Mark as incomplete" : "Mark as complete";
    checkBtn.appendChild(createSvgCheck());
    checkBtn.addEventListener("click", () => toggleTaskCompletion(task));

    const body = document.createElement("div");
    body.className = "task-body";

    const meta = document.createElement("div");
    meta.className = "task-meta";

    const idBadge = document.createElement("span");
    idBadge.className = "task-id";
    idBadge.textContent = `#${task.id}`;
    meta.appendChild(idBadge);

    const statusBadge = document.createElement("span");
    statusBadge.className = `pill ${task.completed ? "done" : "pending"}`;
    statusBadge.textContent = task.completed ? "Completed" : "Pending";
    meta.appendChild(statusBadge);

    const priorityLevel = task.priority || "medium";
    const priorityBadge = document.createElement("span");
    priorityBadge.className = `pill priority-${priorityLevel}`;
    priorityBadge.textContent = priorityLevel;
    meta.appendChild(priorityBadge);

    if (task.category) {
      const catBadge = document.createElement("span");
      catBadge.className = "pill category";
      catBadge.textContent = task.category;
      meta.appendChild(catBadge);
    }

    if (task.due_date) {
      const dueBadge = document.createElement("span");
      dueBadge.className = `pill due${isOverdue ? " overdue" : isDueToday ? " today" : ""}`;
      dueBadge.textContent = isOverdue
        ? `Overdue: ${task.due_date}`
        : isDueToday
        ? `Due Today (${task.due_date})`
        : `Due ${task.due_date}`;
      meta.appendChild(dueBadge);
    }

    const titleEl = document.createElement("h3");
    titleEl.className = "task-title";
    titleEl.textContent = task.title;

    body.appendChild(meta);
    body.appendChild(titleEl);

    if (task.description) {
      const descEl = document.createElement("p");
      descEl.className = "task-desc";
      descEl.textContent = task.description;
      body.appendChild(descEl);
    }

    const actions = document.createElement("div");
    actions.className = "task-actions";

    const editBtn = document.createElement("button");
    editBtn.type = "button";
    editBtn.className = "action-btn";
    editBtn.textContent = "Edit";
    editBtn.setAttribute("aria-label", `Edit task #${task.id}`);
    editBtn.addEventListener("click", () => openEditModal(task));

    const deleteBtn = document.createElement("button");
    deleteBtn.type = "button";
    deleteBtn.className = "action-btn delete";
    deleteBtn.textContent = "Delete";
    deleteBtn.setAttribute("aria-label", `Delete task #${task.id}`);
    deleteBtn.addEventListener("click", () => openDeleteModal(task));

    actions.appendChild(editBtn);
    actions.appendChild(deleteBtn);

    card.appendChild(checkBtn);
    card.appendChild(body);
    card.appendChild(actions);
    return card;
  }

  function renderTasks() {
    taskListEl.innerHTML = "";
    const list = getFilteredAndSortedTasks();
    const today = todayIso();

    if (list.length === 0) {
      emptyStateEl.classList.remove("hidden");
      if (state.tasks.length === 0) {
        emptyTitleEl.textContent = "No tasks yet";
        emptySubtitleEl.textContent = "Add your first task using the form to get started.";
      } else {
        emptyTitleEl.textContent = "No matching tasks";
        emptySubtitleEl.textContent = "Try changing your filters or clearing the search box.";
      }
      return;
    }

    emptyStateEl.classList.add("hidden");
    const fragment = document.createDocumentFragment();
    for (const task of list) {
      fragment.appendChild(createTaskCard(task, today));
    }
    taskListEl.appendChild(fragment);
  }

  async function refreshTasks() {
    const data = await apiRequest("/api/tasks");
    state.tasks = data.tasks;
    state.stats = data.stats;
    state.storage = data.storage || state.storage;
    renderStats();
    renderTasks();
  }

  // Operations
  addForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearInlineError(formError);

    const payload = {
      title: titleInput.value,
      description: descInput.value,
      priority: priorityInput.value,
      due_date: dueDateInput.value,
      category: categoryInput.value,
    };

    addSubmitBtn.disabled = true;
    try {
      const data = await apiRequest("/api/tasks", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      titleInput.value = "";
      descInput.value = "";
      dueDateInput.value = "";
      categoryInput.value = "";
      priorityInput.value = "medium";
      updateCounter(titleInput, titleCounter, 100);
      updateCounter(descInput, descCounter, 500);
      await refreshTasks();
      showToast(`Task #${data.task.id} added!`);
      titleInput.focus();
    } catch (err) {
      showInlineError(formError, err.message);
    } finally {
      addSubmitBtn.disabled = false;
    }
  });

  async function toggleTaskCompletion(task) {
    const action = task.completed ? "incomplete" : "complete";
    try {
      await apiRequest(`/api/tasks/${task.id}/${action}`, { method: "PATCH" });
      await refreshTasks();
      showToast(
        task.completed
          ? `Task #${task.id} marked incomplete`
          : `Task #${task.id} marked complete`
      );
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  // Bulk & Export/Import
  markAllBtn.addEventListener("click", async () => {
    try {
      const res = await apiRequest("/api/tasks/mark-all-complete", { method: "POST" });
      await refreshTasks();
      showToast(`Marked ${res.updated} task(s) complete.`);
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  clearCompletedBtn.addEventListener("click", async () => {
    try {
      const res = await apiRequest("/api/tasks/clear-completed", { method: "POST" });
      await refreshTasks();
      showToast(`Cleared ${res.cleared} completed task(s).`);
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  exportBtn.addEventListener("click", () => {
    window.location.href = "/api/tasks/export";
    showToast("Exporting tasks JSON...");
  });

  importBtn.addEventListener("click", () => {
    importFileInput.value = "";
    importFileInput.click();
  });

  importFileInput.addEventListener("change", async () => {
    const file = importFileInput.files && importFileInput.files[0];
    if (!file) return;

    try {
      const text = await file.text();
      const parsed = JSON.parse(text);
      const tasksArray = Array.isArray(parsed) ? parsed : parsed.tasks;
      if (!Array.isArray(tasksArray)) {
        throw new Error("Invalid JSON format: expected an array or { tasks: [...] }");
      }
      const res = await apiRequest("/api/tasks/import", {
        method: "POST",
        body: JSON.stringify({ tasks: tasksArray }),
      });
      await refreshTasks();
      showToast(`Imported ${res.imported} task(s)!`);
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  // Edit Modal
  function openEditModal(task) {
    clearInlineError(editFormError);
    editIdInput.value = String(task.id);
    editModalIdLabel.textContent = `Task #${task.id}`;
    editTitleInput.value = task.title;
    editPriorityInput.value = task.priority || "medium";
    editDueDateInput.value = task.due_date || "";
    editCategoryInput.value = task.category || "";
    editDescInput.value = task.description || "";
    updateCounter(editTitleInput, editTitleCounter, 100);
    updateCounter(editDescInput, editDescCounter, 500);
    editModal.classList.remove("hidden");
    editTitleInput.focus();
  }

  function closeEditModal() {
    editModal.classList.add("hidden");
    clearInlineError(editFormError);
  }

  editForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearInlineError(editFormError);

    const taskId = Number(editIdInput.value);
    const payload = {
      title: editTitleInput.value,
      description: editDescInput.value,
      priority: editPriorityInput.value,
      due_date: editDueDateInput.value,
      category: editCategoryInput.value,
    };

    editSaveBtn.disabled = true;
    try {
      await apiRequest(`/api/tasks/${taskId}`, {
        method: "PUT",
        body: JSON.stringify(payload),
      });
      closeEditModal();
      await refreshTasks();
      showToast(`Task #${taskId} updated!`);
    } catch (err) {
      showInlineError(editFormError, err.message);
    } finally {
      editSaveBtn.disabled = false;
    }
  });

  editCloseBtn.addEventListener("click", closeEditModal);
  editCancelBtn.addEventListener("click", closeEditModal);
  editModal.addEventListener("click", (event) => {
    if (event.target === editModal) closeEditModal();
  });

  // Delete Modal with Undo support
  function openDeleteModal(task) {
    state.pendingDeleteTask = { ...task };
    deleteModalMessage.textContent = `Delete task #${task.id} ("${task.title}")?`;
    deleteModal.classList.remove("hidden");
    deleteConfirmBtn.focus();
  }

  function closeDeleteModal() {
    state.pendingDeleteTask = null;
    deleteModal.classList.add("hidden");
  }

  deleteConfirmBtn.addEventListener("click", async () => {
    if (!state.pendingDeleteTask) return;
    const deletedSnapshot = state.pendingDeleteTask;
    deleteConfirmBtn.disabled = true;
    try {
      await apiRequest(`/api/tasks/${deletedSnapshot.id}`, { method: "DELETE" });
      closeDeleteModal();
      await refreshTasks();
      showToast(`Task #${deletedSnapshot.id} deleted.`, "success", async () => {
        const restored = await apiRequest("/api/tasks", {
          method: "POST",
          body: JSON.stringify({
            title: deletedSnapshot.title,
            description: deletedSnapshot.description,
            priority: deletedSnapshot.priority,
            due_date: deletedSnapshot.due_date,
            category: deletedSnapshot.category,
          }),
        });
        if (deletedSnapshot.completed) {
          await apiRequest(`/api/tasks/${restored.task.id}/complete`, { method: "PATCH" });
        }
        await refreshTasks();
        showToast(`Restored "${deletedSnapshot.title}" as #${restored.task.id}`);
      });
    } catch (err) {
      closeDeleteModal();
      showToast(err.message, "error");
    } finally {
      deleteConfirmBtn.disabled = false;
    }
  });

  deleteCloseBtn.addEventListener("click", closeDeleteModal);
  deleteCancelBtn.addEventListener("click", closeDeleteModal);
  deleteModal.addEventListener("click", (event) => {
    if (event.target === deleteModal) closeDeleteModal();
  });

  // Filters, Sorting & Search
  filterTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      filterTabs.forEach((btn) => {
        btn.classList.remove("active");
        btn.setAttribute("aria-selected", "false");
      });
      tab.classList.add("active");
      tab.setAttribute("aria-selected", "true");
      state.filter = tab.dataset.filter || "all";
      renderTasks();
    });
  });

  priorityFilterEl.addEventListener("change", () => {
    state.priorityFilter = priorityFilterEl.value;
    renderTasks();
  });

  sortSelectEl.addEventListener("change", () => {
    state.sortBy = sortSelectEl.value;
    renderTasks();
  });

  searchInput.addEventListener("input", () => {
    state.search = searchInput.value;
    renderTasks();
  });

  // Counters & Keyboard shortcuts
  titleInput.addEventListener("input", () => updateCounter(titleInput, titleCounter, 100));
  descInput.addEventListener("input", () => updateCounter(descInput, descCounter, 500));
  editTitleInput.addEventListener("input", () => updateCounter(editTitleInput, editTitleCounter, 100));
  editDescInput.addEventListener("input", () => updateCounter(editDescInput, editDescCounter, 500));

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      if (!editModal.classList.contains("hidden")) closeEditModal();
      if (!deleteModal.classList.contains("hidden")) closeDeleteModal();
    }
  });

  // Initialize
  initTheme();
  updateCounter(titleInput, titleCounter, 100);
  updateCounter(descInput, descCounter, 500);
  refreshTasks().catch((err) => showToast(err.message, "error"));
})();
