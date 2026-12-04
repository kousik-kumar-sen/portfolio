export function formatDate(date: Date): string {
  return date.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    timeZone: 'UTC',
  });
}

export function getReadingTime(body?: string): string {
  const words = (body ?? '')
    .replace(/[#>*_`-]/g, ' ')
    .trim()
    .split(/\s+/)
    .filter(Boolean).length;
  const minutes = Math.max(1, Math.ceil(words / 200));
  return `${minutes} min read`;
}

export function getStatusBadgeClass(status: string): string {
  const normalized = status.toLowerCase().trim();
  if (normalized === 'completed') return 'badge badge-completed';
  if (normalized === 'in progress') return 'badge badge-progress';
  if (normalized === 'idea') return 'badge badge-idea';
  return 'badge';
}

export function getRatingBadgeClass(rating: number): string {
  if (rating >= 9) return 'badge badge-gold';
  if (rating >= 7.5) return 'badge badge-sky';
  return 'badge';
}
