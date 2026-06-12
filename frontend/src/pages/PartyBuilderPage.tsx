import {
  Button,
  Card,
  Container,
  Group,
  Loader,
  NumberInput,
  SimpleGrid,
  Stack,
  Stepper,
  Table,
  Text,
  TextInput,
  Title,
} from '@mantine/core';
import { DatePickerInput } from '@mantine/dates';
import { notifications } from '@mantine/notifications';
import dayjs from 'dayjs';
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../api/client';
import type { Recommendations, Vendor, VendorCategory } from '../api/types';
import { CATEGORY_META, formatRsd, priceRange } from '../api/types';
import { VendorCard } from '../components/VendorCard';

const VENDOR_STEPS: VendorCategory[] = ['venue', 'entertainer', 'caterer', 'cake_shop', 'photographer'];

interface Basics {
  childName: string;
  childAge: number;
  partyDate: Date | null;
  guestCount: number;
  budget: number | '';
  theme: string;
  city: string;
}

function VendorStep({
  category,
  basics,
  selected,
  onSelect,
}: {
  category: VendorCategory;
  basics: Basics;
  selected: Vendor | null;
  onSelect: (vendor: Vendor | null) => void;
}) {
  const [recs, setRecs] = useState<Recommendations | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api
      .get<Recommendations>('/recommendations', {
        params: {
          category,
          city: basics.city,
          child_age: basics.childAge,
          guest_count: basics.guestCount,
          budget_rsd: basics.budget === '' ? undefined : basics.budget,
          theme: basics.theme || undefined,
          limit: 9,
        },
      })
      .then((res) => setRecs(res.data))
      .finally(() => setLoading(false));
  }, [category, basics]);

  if (loading) return <Loader my="xl" />;
  if (!recs || recs.results.length === 0) {
    return <Text c="dimmed">Trenutno nema aktivne ponude u ovoj kategoriji — preskoči korak.</Text>;
  }

  return (
    <Stack>
      <Group justify="space-between">
        <Text c="dimmed" size="sm">
          Preporuke za {basics.city}, uzrast {basics.childAge}, {basics.guestCount} gostiju
        </Text>
        {selected && (
          <Button size="xs" variant="subtle" color="gray" onClick={() => onSelect(null)}>
            Poništi izbor
          </Button>
        )}
      </Group>
      <SimpleGrid cols={{ base: 1, sm: 2, md: 3 }} spacing="md">
        {recs.results.map(({ vendor, reasons }) => (
          <VendorCard
            key={vendor.id}
            vendor={vendor}
            reasons={reasons}
            selected={selected?.id === vendor.id}
            onSelect={(v) => onSelect(selected?.id === v.id ? null : v)}
          />
        ))}
      </SimpleGrid>
    </Stack>
  );
}

export function PartyBuilderPage() {
  const navigate = useNavigate();
  const [active, setActive] = useState(0);
  const [saving, setSaving] = useState(false);
  const [basics, setBasics] = useState<Basics>({
    childName: '',
    childAge: 7,
    partyDate: null,
    guestCount: 12,
    budget: 60000,
    theme: '',
    city: 'Beograd',
  });
  const [selections, setSelections] = useState<Partial<Record<VendorCategory, Vendor | null>>>({});

  const totalSteps = 1 + VENDOR_STEPS.length + 1;
  const basicsValid = basics.childName.trim().length > 0 && basics.city.trim().length > 0;

  const estimate = VENDOR_STEPS.reduce((sum, cat) => {
    const v = selections[cat];
    if (!v || v.price_min == null) return sum;
    return sum + Math.round((v.price_min + (v.price_max ?? v.price_min)) / 2);
  }, 0);

  const save = async () => {
    setSaving(true);
    try {
      await api.post('/parties', {
        child_name: basics.childName,
        child_age: basics.childAge,
        party_date: basics.partyDate ? dayjs(basics.partyDate).format('YYYY-MM-DD') : null,
        guest_count: basics.guestCount,
        budget_rsd: basics.budget === '' ? null : basics.budget,
        theme: basics.theme || null,
        city: basics.city,
        venue_id: selections.venue?.id ?? null,
        entertainer_id: selections.entertainer?.id ?? null,
        caterer_id: selections.caterer?.id ?? null,
        cake_shop_id: selections.cake_shop?.id ?? null,
        photographer_id: selections.photographer?.id ?? null,
      });
      notifications.show({ color: 'green', message: 'Slavlje je sačuvano! 🎉' });
      navigate('/moja-slavlja');
    } catch {
      notifications.show({ color: 'red', message: 'Čuvanje nije uspelo, pokušaj ponovo.' });
    } finally {
      setSaving(false);
    }
  };

  return (
    <Container size="lg">
      <Title order={2} mb="lg">
        🪄 Graditelj slavlja
      </Title>
      <Stepper active={active} onStepClick={setActive} size="sm" wrap={false}>
        <Stepper.Step label="Osnovno" description="O slavljeniku">
          <Card withBorder mt="md" maw={520}>
            <Stack>
              <TextInput
                label="Ime slavljenika"
                required
                value={basics.childName}
                onChange={(e) => setBasics({ ...basics, childName: e.currentTarget.value })}
              />
              <Group grow>
                <NumberInput
                  label="Uzrast"
                  min={1}
                  max={18}
                  value={basics.childAge}
                  onChange={(v) => setBasics({ ...basics, childAge: typeof v === 'number' ? v : 7 })}
                />
                <NumberInput
                  label="Broj gostiju"
                  min={1}
                  value={basics.guestCount}
                  onChange={(v) => setBasics({ ...basics, guestCount: typeof v === 'number' ? v : 12 })}
                />
              </Group>
              <DatePickerInput
                label="Datum slavlja"
                value={basics.partyDate}
                onChange={(value) => setBasics({ ...basics, partyDate: value })}
                clearable
              />
              <Group grow>
                <TextInput
                  label="Grad"
                  required
                  value={basics.city}
                  onChange={(e) => setBasics({ ...basics, city: e.currentTarget.value })}
                />
                <NumberInput
                  label="Budžet (RSD)"
                  min={0}
                  step={5000}
                  value={basics.budget}
                  onChange={(v) => setBasics({ ...basics, budget: typeof v === 'number' ? v : '' })}
                />
              </Group>
              <TextInput
                label="Tema"
                placeholder="npr. superheroji, svemir, princeze…"
                value={basics.theme}
                onChange={(e) => setBasics({ ...basics, theme: e.currentTarget.value })}
              />
            </Stack>
          </Card>
        </Stepper.Step>

        {VENDOR_STEPS.map((category) => (
          <Stepper.Step
            key={category}
            label={CATEGORY_META[category].label}
            description={selections[category]?.name ?? 'Nije izabrano'}
          >
            <VendorStep
              category={category}
              basics={basics}
              selected={selections[category] ?? null}
              onSelect={(vendor) => setSelections({ ...selections, [category]: vendor })}
            />
          </Stepper.Step>
        ))}

        <Stepper.Step label="Pregled" description="Sačuvaj">
          <Card withBorder mt="md">
            <Title order={4} mb="sm">
              {basics.childName} puni {basics.childAge} — {basics.city}
              {basics.partyDate ? `, ${dayjs(basics.partyDate).format('DD.MM.YYYY.')}` : ''}
            </Title>
            <Table>
              <Table.Tbody>
                {VENDOR_STEPS.map((category) => {
                  const vendor = selections[category];
                  return (
                    <Table.Tr key={category}>
                      <Table.Td>
                        {CATEGORY_META[category].emoji} {CATEGORY_META[category].label}
                      </Table.Td>
                      <Table.Td>{vendor ? vendor.name : <Text c="dimmed">— preskočeno —</Text>}</Table.Td>
                      <Table.Td>{vendor ? priceRange(vendor) : ''}</Table.Td>
                    </Table.Tr>
                  );
                })}
                <Table.Tr>
                  <Table.Td fw={700}>Procena ukupno</Table.Td>
                  <Table.Td />
                  <Table.Td fw={700}>{estimate > 0 ? formatRsd(estimate) : '—'}</Table.Td>
                </Table.Tr>
              </Table.Tbody>
            </Table>
          </Card>
        </Stepper.Step>
      </Stepper>

      <Group mt="xl">
        <Button variant="default" disabled={active === 0} onClick={() => setActive(active - 1)}>
          Nazad
        </Button>
        {active < totalSteps - 1 ? (
          <Button disabled={active === 0 && !basicsValid} onClick={() => setActive(active + 1)}>
            Dalje
          </Button>
        ) : (
          <Button loading={saving} disabled={!basicsValid} onClick={save}>
            🎉 Sačuvaj slavlje
          </Button>
        )}
      </Group>
    </Container>
  );
}
