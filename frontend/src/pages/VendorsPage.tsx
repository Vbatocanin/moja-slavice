import {
  Container,
  Group,
  Loader,
  NumberInput,
  Select,
  SimpleGrid,
  Text,
  TextInput,
  Title,
} from '@mantine/core';
import { useDebouncedValue } from '@mantine/hooks';
import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { api } from '../api/client';
import type { Vendor } from '../api/types';
import { CATEGORY_META, SLUG_TO_CATEGORY } from '../api/types';
import { VendorCard } from '../components/VendorCard';

export function VendorsPage() {
  const { slug } = useParams();
  const category = SLUG_TO_CATEGORY[slug ?? ''] ?? 'venue';
  const meta = CATEGORY_META[category];

  const [vendors, setVendors] = useState<Vendor[]>([]);
  const [cities, setCities] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [city, setCity] = useState<string | null>(null);
  const [search, setSearch] = useState('');
  const [maxPrice, setMaxPrice] = useState<number | ''>('');
  const [debouncedSearch] = useDebouncedValue(search, 300);

  useEffect(() => {
    api.get<string[]>('/vendors/cities').then((res) => setCities(res.data));
  }, []);

  useEffect(() => {
    setLoading(true);
    api
      .get<Vendor[]>('/vendors', {
        params: {
          category,
          city: city || undefined,
          search: debouncedSearch || undefined,
          max_price: maxPrice === '' ? undefined : maxPrice,
        },
      })
      .then((res) => setVendors(res.data))
      .finally(() => setLoading(false));
  }, [category, city, debouncedSearch, maxPrice]);

  return (
    <Container size="lg">
      <Title order={2} mb="md">
        {meta.emoji} {meta.label}
      </Title>
      <Group mb="lg" align="end">
        <TextInput
          label="Pretraga"
          placeholder="Naziv ili opis…"
          value={search}
          onChange={(e) => setSearch(e.currentTarget.value)}
        />
        <Select
          label="Grad"
          placeholder="Svi gradovi"
          data={cities}
          value={city}
          onChange={setCity}
          clearable
        />
        <NumberInput
          label="Maks. cena (RSD)"
          placeholder="npr. 20000"
          min={0}
          step={1000}
          value={maxPrice}
          onChange={(value) => setMaxPrice(typeof value === 'number' ? value : '')}
        />
      </Group>
      {loading ? (
        <Loader />
      ) : vendors.length === 0 ? (
        <Text c="dimmed">Nema rezultata za zadate filtere.</Text>
      ) : (
        <SimpleGrid cols={{ base: 1, sm: 2, md: 3 }} spacing="md">
          {vendors.map((vendor) => (
            <VendorCard key={vendor.id} vendor={vendor} />
          ))}
        </SimpleGrid>
      )}
    </Container>
  );
}
