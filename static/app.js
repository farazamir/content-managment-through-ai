document.addEventListener('DOMContentLoaded', () => {
    const fetchBtn = document.getElementById('fetchBtn');
    const publishBtn = document.getElementById('publishBtn');
    const topicInput = document.getElementById('topicInput');
    const draftEditor = document.getElementById('draftEditor');
    const editorSection = document.getElementById('editorSection');
    const toast = document.getElementById('toast');

    // UI Helpers
    const showToast = (message, duration = 3000) => {
        toast.textContent = message;
        toast.classList.remove('hidden');
        setTimeout(() => toast.classList.add('hidden'), duration);
    };

    const getSelectedCheckboxes = (className) => {
        const checkboxes = document.querySelectorAll(`.${className}:checked`);
        return Array.from(checkboxes).map(cb => cb.value);
    };

    const setLoading = (btn, spinnerId, textSpanSelector, loadingText) => {
        btn.disabled = true;
        document.getElementById(spinnerId).classList.remove('hidden');
        btn.querySelector(textSpanSelector).textContent = loadingText;
    };

    const resetLoading = (btn, spinnerId, textSpanSelector, originalText) => {
        btn.disabled = false;
        document.getElementById(spinnerId).classList.add('hidden');
        btn.querySelector(textSpanSelector).textContent = originalText;
    };

    // Step 1: Fetch and Draft
    fetchBtn.addEventListener('click', async () => {
        const topic = topicInput.value.trim();
        if (!topic) {
            showToast("Please enter a topic first.");
            return;
        }

        const sources = getSelectedCheckboxes('source-cb');
        if (sources.length === 0) {
            showToast("Please select at least one data source.");
            return;
        }

        setLoading(fetchBtn, 'fetchSpinner', '.btn-text', 'Fetching & AI Drafting...');

        try {
            const response = await fetch('/api/draft', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ topic, sources })
            });

            const data = await response.json();

            if (data.success) {
                draftEditor.value = data.draft;
                editorSection.classList.remove('hidden');
                showToast("Draft generated successfully! You can now edit it.");
                
                // Smooth scroll to editor
                editorSection.scrollIntoView({ behavior: 'smooth' });
            } else {
                showToast(data.message || "Failed to generate draft.");
            }
        } catch (error) {
            console.error("Error:", error);
            showToast("An error occurred while fetching data.");
        } finally {
            resetLoading(fetchBtn, 'fetchSpinner', '.btn-text', 'Generate Draft');
        }
    });

    // Step 2: Publish
    publishBtn.addEventListener('click', async () => {
        const content = draftEditor.value.trim();
        if (!content) {
            showToast("Draft content cannot be empty.");
            return;
        }

        const platforms = getSelectedCheckboxes('platform-cb');
        if (platforms.length === 0) {
            showToast("Please select at least one platform to publish to.");
            return;
        }

        setLoading(publishBtn, 'publishSpinner', '.btn-text', 'Publishing...');

        try {
            const response = await fetch('/api/publish', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ content, platforms })
            });

            const data = await response.json();

            if (data.success) {
                let resultMsg = "Published! Results: ";
                for (const [platform, status] of Object.entries(data.results)) {
                    resultMsg += `${platform.toUpperCase()}: ${status}. `;
                }
                showToast(resultMsg, 5000);
            } else {
                showToast(data.message || "Failed to publish.");
            }
        } catch (error) {
            console.error("Error:", error);
            showToast("An error occurred while publishing.");
        } finally {
            resetLoading(publishBtn, 'publishSpinner', '.btn-text', 'Publish Now');
        }
    });
});
