export type VendorCategory = 'venue' | 'entertainer' | 'caterer' | 'cake_shop' | 'photographer';

export type PartyStatus = 'draft' | 'planned' | 'confirmed' | 'done' | 'cancelled';

export interface User {
  id: number;
  email: string;
  full_name: string;
  city: string | null;
  is_admin: boolean;
}

export interface Token {
  access_token: string;
  user: User;
}

export interface Vendor {
  id: number;
  name: string;
  category: VendorCategory;
  city: string;
  address: string | null;
  description: string | null;
  price_min: number | null;
  price_max: number | null;
  rating: number | null;
  capacity: number | null;
  age_min: number | null;
  age_max: number | null;
  phone: string | null;
  email: string | null;
  website: string | null;
  image_url: string | null;
  tags: string[] | null;
  is_active: boolean;
}

export interface Party {
  id: number;
  child_name: string;
  child_age: number;
  party_date: string | null;
  guest_count: number;
  budget_rsd: number | null;
  theme: string | null;
  city: string;
  notes: string | null;
  status: PartyStatus;
  venue: Vendor | null;
  entertainer: Vendor | null;
  caterer: Vendor | null;
  cake_shop: Vendor | null;
  photographer: Vendor | null;
  estimated_cost_rsd: number | null;
}

export interface RecommendedVendor {
  vendor: Vendor;
  score: number;
  reasons: string[];
}

export interface Recommendations {
  category: VendorCategory;
  results: RecommendedVendor[];
}

export const CATEGORY_META: Record<
  VendorCategory,
  { label: string; slug: string; emoji: string; partyField: string }
> = {
  venue: { label: 'Prostori i igraonice', slug: 'prostori', emoji: '🏰', partyField: 'venue_id' },
  entertainer: { label: 'Animatori', slug: 'animatori', emoji: '🤹', partyField: 'entertainer_id' },
  caterer: { label: 'Hrana i ketering', slug: 'hrana', emoji: '🍕', partyField: 'caterer_id' },
  cake_shop: { label: 'Torte', slug: 'torte', emoji: '🎂', partyField: 'cake_shop_id' },
  photographer: { label: 'Fotografi', slug: 'fotografi', emoji: '📸', partyField: 'photographer_id' },
};

export const SLUG_TO_CATEGORY: Record<string, VendorCategory> = Object.fromEntries(
  Object.entries(CATEGORY_META).map(([category, meta]) => [meta.slug, category as VendorCategory])
);

export function formatRsd(value: number | null): string {
  if (value == null) return '—';
  return `${value.toLocaleString('sr-RS')} RSD`;
}

export function priceRange(vendor: Vendor): string {
  if (vendor.price_min == null) return 'Cena na upit';
  if (vendor.price_max == null || vendor.price_max === vendor.price_min) {
    return `od ${formatRsd(vendor.price_min)}`;
  }
  return `${formatRsd(vendor.price_min)} – ${formatRsd(vendor.price_max)}`;
}
