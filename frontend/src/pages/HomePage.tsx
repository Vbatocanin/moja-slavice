import { Button, Card, Container, Group, SimpleGrid, Stack, Text, Title } from '@mantine/core';
import { Link } from 'react-router-dom';
import { CATEGORY_META } from '../api/types';

export function HomePage() {
  return (
    <Container size="lg">
      <Stack align="center" py="xl" gap="md">
        <Title order={1} ta="center">
          Isplaniraj savršen dečiji rođendan 🎈
        </Title>
        <Text c="dimmed" ta="center" maw={600}>
          Moja Slavica okuplja igraonice, animatore, ketering, poslastičarnice i fotografe iz cele
          Srbije na jednom mestu. Sastavi slavlje korak po korak uz pametne preporuke.
        </Text>
        <Group>
          <Button size="lg" component={Link} to="/graditelj">
            🪄 Pokreni graditelj slavlja
          </Button>
          <Button size="lg" variant="light" component={Link} to="/ponuda/prostori">
            Pregledaj ponudu
          </Button>
        </Group>
      </Stack>

      <SimpleGrid cols={{ base: 1, sm: 2, md: 3 }} spacing="md" mt="md">
        {Object.values(CATEGORY_META).map((meta) => (
          <Card key={meta.slug} withBorder shadow="sm" component={Link} to={`/ponuda/${meta.slug}`}>
            <Text size="xl">{meta.emoji}</Text>
            <Text fw={700} mt="xs">
              {meta.label}
            </Text>
            <Text size="sm" c="dimmed">
              Pogledaj aktivnu ponudu po gradovima i cenama.
            </Text>
          </Card>
        ))}
      </SimpleGrid>
    </Container>
  );
}
