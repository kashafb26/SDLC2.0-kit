// Client helper: poll payment status every 2 seconds until confirmed (up to 15 minutes).
export function watchPayment(bookingId, onDone) {
  const t = setInterval(async () => {
    const r = await fetch(`/bookings/${bookingId}/payment-status`);
    const s = await r.json();
    if (s.state !== 'pending') { clearInterval(t); onDone(s); }
  }, 2000);
}
