import { Badge, Button, Card, Group, Rating, Stack, Text } from '@mantine/core';
import type { Vendor } from '../api/types';
import { priceRange } from '../api/types';

interface Props {
  vendor: Vendor;
  reasons?: string[];
  selected?: boolean;
  onSelect?: (vendor: Vendor) => void;
}

export function VendorCard({ vendor, reasons, selected, onSelect }: Props) {
  return (
    <Card
      withBorder
      shadow={selected ? 'md' : 'sm'}
      style={selected ? { borderColor: 'var(--mantine-color-grape-5)', borderWidth: 2 } : undefined}
    >
      <Stack gap="xs">
        <Group justify="space-between" wrap="nowrap">
          <Text fw={700}>{vendor.name}</Text>
          {vendor.rating != null && <Rating value={vendor.rating} fractions={2} readOnly size="sm" />}
        </Group>
        <Group gap="xs">
          <Badge variant="light">{vendor.city}</Badge>
          {vendor.capacity != null && <Badge variant="light" color="blue">do {vendor.capacity} gostiju</Badge>}
          {vendor.age_min != null && (
            <Badge variant="light" color="teal">
              uzrast {vendor.age_min}–{vendor.age_max ?? '18'}
            </Badge>
          )}
        </Group>
        {vendor.description && (
          <Text size="sm" c="dimmed" lineClamp={3}>
            {vendor.description}
          </Text>
        )}
        {vendor.tags && vendor.tags.length > 0 && (
          <Group gap={4}>
            {vendor.tags.map((tag) => (
              <Badge key={tag} size="xs" variant="outline" color="gray">
                {tag}
              </Badge>
            ))}
          </Group>
        )}
        {reasons && reasons.length > 0 && (
          <Text size="xs" c="grape">
            ✓ {reasons.join(' · ')}
          </Text>
        )}
        <Group justify="space-between" mt="xs">
          <Text fw={600} size="sm">
            {priceRange(vendor)}
          </Text>
          <Group gap="xs">
            {vendor.phone && (
              <Text size="xs" c="dimmed">
                {vendor.phone}
              </Text>
            )}
            {onSelect && (
              <Button size="xs" variant={selected ? 'filled' : 'light'} onClick={() => onSelect(vendor)}>
                {selected ? 'Izabrano ✓' : 'Izaberi'}
              </Button>
            )}
          </Group>
        </Group>
      </Stack>
    </Card>
  );
}
