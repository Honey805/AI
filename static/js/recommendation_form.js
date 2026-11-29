/**
 * Multi-Step Recommendation Preference Form Wizard
 * Handles interactive steps, dynamic Day-Colour AJAX lookups,
 * budget sliders, and preference review summary.
 */

let currentStep = 1;
const totalSteps = 11;

document.addEventListener('DOMContentLoaded', function () {
  initWizard();
  initDayColorWatcher();
  initBudgetControls();
  initReviewSummary();
});

function initWizard() {
  updateWizardDisplay();

  document.querySelectorAll('.btn-next-step').forEach(btn => {
    btn.addEventListener('click', () => {
      if (validateCurrentStep()) {
        if (currentStep < totalSteps) {
          currentStep++;
          updateWizardDisplay();
          window.scrollTo({ top: 120, behavior: 'smooth' });
        }
      }
    });
  });

  document.querySelectorAll('.btn-prev-step').forEach(btn => {
    btn.addEventListener('click', () => {
      if (currentStep > 1) {
        currentStep--;
        updateWizardDisplay();
        window.scrollTo({ top: 120, behavior: 'smooth' });
      }
    });
  });

  // Step indicator nodes
  document.querySelectorAll('.step-node').forEach(node => {
    node.addEventListener('click', function () {
      const targetStep = parseInt(this.getAttribute('data-step'));
      if (targetStep < currentStep || validateCurrentStep()) {
        currentStep = targetStep;
        updateWizardDisplay();
        window.scrollTo({ top: 120, behavior: 'smooth' });
      }
    });
  });
}

function updateWizardDisplay() {
  // Show active step section, hide others
  document.querySelectorAll('.wizard-step-section').forEach(sec => {
    const stepNum = parseInt(sec.getAttribute('data-step'));
    sec.classList.toggle('d-none', stepNum !== currentStep);
  });

  // Update step nodes
  document.querySelectorAll('.step-node').forEach(node => {
    const s = parseInt(node.getAttribute('data-step'));
    node.classList.remove('active', 'completed');
    if (s === currentStep) {
      node.classList.add('active');
    } else if (s < currentStep) {
      node.classList.add('completed');
    }
  });

  // Update progress bar
  const progressBar = document.getElementById('wizardProgressBar');
  if (progressBar) {
    const pct = ((currentStep - 1) / (totalSteps - 1)) * 100;
    progressBar.style.width = `${pct}%`;
  }

  // If on last step, refresh review summary
  if (currentStep === totalSteps) {
    populateReviewSummary();
  }
}

function validateCurrentStep() {
  const currentSec = document.querySelector(`.wizard-step-section[data-step="${currentStep}"]`);
  if (!currentSec) return true;

  // Check required radios
  const requiredRadios = currentSec.querySelectorAll('input[type="radio"][required]');
  if (requiredRadios.length > 0) {
    const name = requiredRadios[0].name;
    const checked = currentSec.querySelector(`input[name="${name}"]:checked`);
    if (!checked) {
      showToast('Please make a selection to continue.', 'warning');
      return false;
    }
  }

  return true;
}

function initDayColorWatcher() {
  const yearSelect = document.getElementById('festivalYearSelect');
  const dayRadios = document.querySelectorAll('input[name="navratri_day"]');

  function fetchColor() {
    const year = yearSelect ? yearSelect.value : 2026;
    const selectedDayRadio = document.querySelector('input[name="navratri_day"]:checked');
    const day = selectedDayRadio ? selectedDayRadio.value : 1;

    fetch(`/api/day-color/${year}/${day}`)
      .then(res => res.json())
      .then(data => {
        if (data.status === 'success') {
          // Update preview card
          const swatch = document.getElementById('dayColorSwatch');
          const nameSpan = document.getElementById('dayColorName');
          const descSpan = document.getElementById('dayColorDesc');
          const dayRadioLabel = document.getElementById('officialDayColorLabel');

          if (swatch) swatch.style.backgroundColor = data.colour_hex;
          if (nameSpan) nameSpan.textContent = data.colour_name;
          if (descSpan) descSpan.textContent = data.description;
          if (dayRadioLabel) {
            dayRadioLabel.innerHTML = `<span class="color-dot me-1" style="background-color: ${data.colour_hex}"></span> Official Day ${day} Colour (${data.colour_name})`;
          }
        }
      })
      .catch(err => console.error('Day color fetch error:', err));
  }

  if (yearSelect) yearSelect.addEventListener('change', fetchColor);
  dayRadios.forEach(r => r.addEventListener('change', fetchColor));
  fetchColor();
}

function initBudgetControls() {
  const budgetTierRadios = document.querySelectorAll('input[name="budget_tier"]');
  const customBudgetToggle = document.getElementById('toggleCustomBudget');
  const customBudgetBox = document.getElementById('customBudgetBox');
  const minBudgetInput = document.getElementById('customMinBudget');
  const maxBudgetInput = document.getElementById('customMaxBudget');
  const minBudgetVal = document.getElementById('minBudgetVal');
  const maxBudgetVal = document.getElementById('maxBudgetVal');

  const tierMap = {
    'Under ₹500': [0, 500],
    '₹500–₹1,000': [500, 1000],
    '₹1,000–₹2,000': [1000, 2000],
    '₹2,000–₹3,000': [2000, 3000],
    '₹3,000–₹5,000': [3000, 5000],
    'Above ₹5,000': [5000, 10000]
  };

  budgetTierRadios.forEach(radio => {
    radio.addEventListener('change', function () {
      if (tierMap[this.value] && minBudgetInput && maxBudgetInput) {
        minBudgetInput.value = tierMap[this.value][0];
        maxBudgetInput.value = tierMap[this.value][1];
        if (minBudgetVal) minBudgetVal.textContent = `₹${parseInt(minBudgetInput.value).toLocaleString('en-IN')}`;
        if (maxBudgetVal) maxBudgetVal.textContent = `₹${parseInt(maxBudgetInput.value).toLocaleString('en-IN')}`;
      }
    });
  });

  if (minBudgetInput) {
    minBudgetInput.addEventListener('input', function () {
      if (maxBudgetInput && parseInt(this.value) > parseInt(maxBudgetInput.value)) {
        maxBudgetInput.value = this.value;
        if (maxBudgetVal) maxBudgetVal.textContent = `₹${parseInt(maxBudgetInput.value).toLocaleString('en-IN')}`;
      }
      if (minBudgetVal) minBudgetVal.textContent = `₹${parseInt(this.value).toLocaleString('en-IN')}`;
    });
  }
  if (maxBudgetInput) {
    maxBudgetInput.addEventListener('input', function () {
      if (minBudgetInput && parseInt(this.value) < parseInt(minBudgetInput.value)) {
        minBudgetInput.value = this.value;
        if (minBudgetVal) minBudgetVal.textContent = `₹${parseInt(minBudgetInput.value).toLocaleString('en-IN')}`;
      }
      if (maxBudgetVal) maxBudgetVal.textContent = `₹${parseInt(this.value).toLocaleString('en-IN')}`;
    });
  }
}

function initReviewSummary() {
  // Handled in populateReviewSummary
}

function populateReviewSummary() {
  const form = document.getElementById('recommendationWizardForm');
  if (!form) return;

  const getCheckedValue = (name) => {
    const el = form.querySelector(`input[name="${name}"]:checked`);
    return el ? el.value : 'Not selected';
  };

  const day = getCheckedValue('navratri_day');
  const year = form.querySelector('#festivalYearSelect') ? form.querySelector('#festivalYearSelect').value : 2026;
  const gender = getCheckedValue('gender');
  const outfitType = getCheckedValue('outfit_type');
  const eventType = getCheckedValue('event_type');
  const venue = getCheckedValue('venue');
  const maxBudget = form.querySelector('#customMaxBudget') ? form.querySelector('#customMaxBudget').value : 3000;
  const color = getCheckedValue('preferred_colour');
  const style = getCheckedValue('fashion_style');
  const comfort = getCheckedValue('comfort_preference');

  const summaryContainer = document.getElementById('reviewSummaryContainer');
  if (summaryContainer) {
    summaryContainer.innerHTML = `
      <div class="row g-3">
        <div class="col-6 col-md-4">
          <div class="p-3 bg-light rounded-3 border">
            <span class="text-muted d-block small">Day & Festival</span>
            <span class="fw-bold text-dark">Day ${day} (${year})</span>
          </div>
        </div>
        <div class="col-6 col-md-4">
          <div class="p-3 bg-light rounded-3 border">
            <span class="text-muted d-block small">Gender Fit</span>
            <span class="fw-bold text-dark">${gender}</span>
          </div>
        </div>
        <div class="col-6 col-md-4">
          <div class="p-3 bg-light rounded-3 border">
            <span class="text-muted d-block small">Outfit Category</span>
            <span class="fw-bold text-dark">${outfitType}</span>
          </div>
        </div>
        <div class="col-6 col-md-4">
          <div class="p-3 bg-light rounded-3 border">
            <span class="text-muted d-block small">Event</span>
            <span class="fw-bold text-dark">${eventType}</span>
          </div>
        </div>
        <div class="col-6 col-md-4">
          <div class="p-3 bg-light rounded-3 border">
            <span class="text-muted d-block small">Venue</span>
            <span class="fw-bold text-dark">${venue}</span>
          </div>
        </div>
        <div class="col-6 col-md-4">
          <div class="p-3 bg-light rounded-3 border">
            <span class="text-muted d-block small">Max Budget</span>
            <span class="fw-bold text-primary">Up to ₹${parseInt(maxBudget).toLocaleString('en-IN')}</span>
          </div>
        </div>
        <div class="col-6 col-md-4">
          <div class="p-3 bg-light rounded-3 border">
            <span class="text-muted d-block small">Preferred Colour</span>
            <span class="fw-bold text-dark">${color}</span>
          </div>
        </div>
        <div class="col-6 col-md-4">
          <div class="p-3 bg-light rounded-3 border">
            <span class="text-muted d-block small">Fashion Style</span>
            <span class="fw-bold text-dark">${style}</span>
          </div>
        </div>
        <div class="col-6 col-md-4">
          <div class="p-3 bg-light rounded-3 border">
            <span class="text-muted d-block small">Comfort Priority</span>
            <span class="fw-bold text-dark">${comfort}</span>
          </div>
        </div>
      </div>
    `;
  }
}
