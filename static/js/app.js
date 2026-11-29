/**
 * Navratri AI Stylist - Global Frontend Logic
 * Manages favorites toggling, comparison tray, feedback modal, and toast alerts.
 */

document.addEventListener('DOMContentLoaded', function () {
  // 1. Favorite Outfits AJAX Toggle
  document.querySelectorAll('.btn-fav-toggle').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.preventDefault();
      const outfitId = this.getAttribute('data-outfit-id');
      const icon = this.querySelector('i');
      const textSpan = this.querySelector('.fav-text');

      fetch(`/api/favorite/${outfitId}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        }
      })
      .then(res => {
        if (res.status === 401) {
          window.location.href = '/login?next=' + encodeURIComponent(window.location.pathname);
          return null;
        }
        return res.json();
      })
      .then(data => {
        if (!data) return;
        if (data.status === 'success') {
          if (data.is_favorite) {
            icon.classList.remove('bi-heart');
            icon.classList.add('bi-heart-fill', 'text-danger');
            if (textSpan) textSpan.textContent = 'Favorited';
            showToast('Added to your favorite outfits!', 'success');
          } else {
            icon.classList.remove('bi-heart-fill', 'text-danger');
            icon.classList.add('bi-heart');
            if (textSpan) textSpan.textContent = 'Save Favorite';
            showToast('Removed from favorites.', 'info');
          }
        }
      })
      .catch(err => {
        console.error('Error toggling favorite:', err);
      });
    });
  });

  // 2. Comparison Tray Management
  const compareCheckboxes = document.querySelectorAll('.compare-check');
  const compareTray = document.getElementById('compareTray');
  const compareCount = document.getElementById('compareCount');
  const compareBtn = document.getElementById('compareBtn');

  if (compareCheckboxes.length > 0 && compareTray) {
    function updateCompareTray() {
      const selected = Array.from(compareCheckboxes)
        .filter(c => c.checked)
        .map(c => c.value);

      if (selected.length > 0) {
        compareTray.classList.remove('d-none');
        if (compareCount) compareCount.textContent = selected.length;
        if (compareBtn) {
          compareBtn.href = `/compare?ids=${selected.join(',')}`;
          compareBtn.classList.toggle('disabled', selected.length < 2);
        }
      } else {
        compareTray.classList.add('d-none');
      }
    }

    compareCheckboxes.forEach(cb => {
      cb.addEventListener('change', updateCompareTray);
    });
  }

  // 3. User Feedback Submission via AJAX
  const feedbackForm = document.getElementById('feedbackForm');
  if (feedbackForm) {
    feedbackForm.addEventListener('submit', function (e) {
      e.preventDefault();
      const formData = new FormData(this);
      const submitBtn = this.querySelector('button[type="submit"]');
      if (submitBtn) submitBtn.disabled = true;

      fetch('/api/feedback', {
        method: 'POST',
        body: formData
      })
      .then(res => res.json())
      .then(data => {
        if (data.status === 'success') {
          const feedbackModal = bootstrap.Modal.getInstance(document.getElementById('feedbackModal'));
          if (feedbackModal) feedbackModal.hide();
          showToast(data.message, 'success');
          feedbackForm.reset();
        } else {
          showToast(data.message || 'Error recording feedback.', 'danger');
        }
      })
      .catch(err => {
        showToast('Network error while saving feedback.', 'danger');
      })
      .finally(() => {
        if (submitBtn) submitBtn.disabled = false;
      });
    });
  }
});

// Toast notification utility
function showToast(message, type = 'info') {
  let toastContainer = document.getElementById('toastContainer');
  if (!toastContainer) {
    toastContainer = document.createElement('div');
    toastContainer.id = 'toastContainer';
    toastContainer.className = 'toast-container position-fixed bottom-0 end-0 p-3';
    toastContainer.style.zIndex = '9999';
    document.body.appendChild(toastContainer);
  }

  const toastId = 'toast_' + Date.now();
  const bgClass = type === 'success' ? 'bg-success text-white' : (type === 'danger' ? 'bg-danger text-white' : 'bg-dark text-white');
  const toastHtml = `
    <div id="${toastId}" class="toast align-items-center ${bgClass} border-0 shadow-lg" role="alert" aria-live="assertive" aria-atomic="true">
      <div class="d-flex">
        <div class="toast-body fw-semibold">
          ${message}
        </div>
        <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
      </div>
    </div>
  `;
  toastContainer.insertAdjacentHTML('beforeend', toastHtml);
  const toastElement = document.getElementById(toastId);
  const bsToast = new bootstrap.Toast(toastElement, { delay: 3500 });
  bsToast.show();
  toastElement.addEventListener('hidden.bs.toast', () => toastElement.remove());
}
