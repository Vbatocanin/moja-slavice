import {
  Badge,
  Button,
  Card,
  Container,
  Group,
  Loader,
  Stack,
  Table,
  Text,
  Title,
} from '@mantine/core';
import { notifications } from '@mantine/notifications';
import dayjs from 'dayjs';
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api/client';
import type { Party, PartyStatus } from '../api/types';
import { CATEGORY_META, formatRsd } from '../api/types';

const STATUS_META: Record<PartyStatus, { label: string; color: string }> = {
  draft: { label: 'Nacrt', color: 'gray' },
  planned: { label: 'Isplanirano', color: 'blue' },
  confirmed: { label: 'Potvrđeno', color: 'green' },
  done: { label: 'Održano', color: 'teal' },
  cancelled: { label: 'Otkazano', color: 'red' },
};

export function MyPartiesPage() {
  const [parties, setParties] = useState<Party[]>([]);
  const [loading, setLoading] = useState(true);

  const load = () => {
    api
      .get<Party[]>('/parties')
      .then((res) => setParties(res.data))
      .finally(() => setLoading(false));
  };

  useEffect(load, []);

  const remove = async (id: number) => {
    await api.delete(`/parties/${id}`);
    notifications.show({ message: 'Slavlje je obrisano.' });
    load();
  };

  const confirm = async (id: number) => {
    await api.patch(`/parties/${id}`, { status: 'confirmed' });
    load();
  };

  if (loading) return <Loader m="xl" />;

  return (
    <Container size="lg">
      <Group justify="space-between" mb="lg">
        <Title order={2}>🗓️ Moja slavlja</Title>
        <Button component={Link} to="/graditelj">
          + Novo slavlje
        </Button>
      </Group>
      {parties.length === 0 ? (
        <Text c="dimmed">Još nema sačuvanih slavlja — pokreni graditelj i sastavi prvo!</Text>
      ) : (
        <Stack>
          {parties.map((party) => (
            <Card key={party.id} withBorder shadow="sm">
              <Group justify="space-between" mb="xs">
                <Group>
                  <Text fw={700}>
                    {party.child_name} puni {party.child_age} 🎂
                  </Text>
                  <Badge color={STATUS_META[party.status].color}>
                    {STATUS_META[party.status].label}
                  </Badge>
                </Group>
                <Text size="sm" c="dimmed">
                  {party.city}
                  {party.party_date ? ` · ${dayjs(party.party_date).format('DD.MM.YYYY.')}` : ''} ·{' '}
                  {party.guest_count} gostiju
                </Text>
              </Group>
              <Table withRowBorders={false} verticalSpacing={4}>
                <Table.Tbody>
                  {(
                    [
                      ['venue', party.venue],
                      ['entertainer', party.entertainer],
                      ['caterer', party.caterer],
                      ['cake_shop', party.cake_shop],
                      ['photographer', party.photographer],
                    ] as const
                  ).map(([category, vendor]) =>
                    vendor ? (
                      <Table.Tr key={category}>
                        <Table.Td w={220}>
                          {CATEGORY_META[category].emoji} {CATEGORY_META[category].label}
                        </Table.Td>
                        <Table.Td>{vendor.name}</Table.Td>
                        <Table.Td>{vendor.phone ?? ''}</Table.Td>
                      </Table.Tr>
                    ) : null
                  )}
                </Table.Tbody>
              </Table>
              <Group justify="space-between" mt="sm">
                <Text fw={600} size="sm">
                  Procena: {formatRsd(party.estimated_cost_rsd)}
                  {party.budget_rsd != null && ` / budžet ${formatRsd(party.budget_rsd)}`}
                </Text>
                <Group gap="xs">
                  {party.status !== 'confirmed' && party.status !== 'done' && (
                    <Button size="xs" variant="light" color="green" onClick={() => confirm(party.id)}>
                      Potvrdi
                    </Button>
                  )}
                  <Button size="xs" variant="light" color="red" onClick={() => remove(party.id)}>
                    Obriši
                  </Button>
                </Group>
              </Group>
            </Card>
          ))}
        </Stack>
      )}
    </Container>
  );
}
