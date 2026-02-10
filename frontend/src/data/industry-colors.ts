const INDUSTRY_COLORS: Record<string, string> = {
  'FinTech': '#2563eb',
  'Fintech': '#2563eb',
  'Health': '#059669',
  'Healthcare': '#059669',
  'HealthTech': '#059669',
  'Education': '#7c3aed',
  'EdTech': '#7c3aed',
  'E-commerce': '#db2777',
  'Ecommerce': '#db2777',
  'SaaS': '#0891b2',
  'Food': '#d97706',
  'Food & Beverage': '#d97706',
  'FoodTech': '#d97706',
  'Real Estate': '#65a30d',
  'PropTech': '#65a30d',
  'Logistics': '#6366f1',
  'Travel': '#0d9488',
  'Legal': '#7c3aed',
  'Agriculture': '#65a30d',
};

export function getIndustryColor(industry: string | undefined): string {
  if (!industry) return '#e8552e';
  for (const key in INDUSTRY_COLORS) {
    if (industry.toLowerCase().includes(key.toLowerCase())) {
      return INDUSTRY_COLORS[key];
    }
  }
  return '#e8552e';
}
