// Small progressive enhancement: keep date inputs from selecting past dates.
(() => {
  const today = new Date();
  const localToday = new Date(today.getTime() - today.getTimezoneOffset() * 60000).toISOString().slice(0,10);
  document.querySelectorAll('input[type="date"]').forEach(input => { input.min = localToday; });
  const pickup = document.querySelector('[name="pickup_date"]');
  const returned = document.querySelector('[name="return_date"]');
  if (pickup && returned) pickup.addEventListener('change', () => { returned.min = pickup.value || localToday; if (returned.value && returned.value < pickup.value) returned.value = pickup.value; });
})();
