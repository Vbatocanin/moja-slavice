import {
  AppShell,
  Burger,
  Button,
  Group,
  NavLink as MantineNavLink,
  Text,
} from '@mantine/core';
import { useDisclosure } from '@mantine/hooks';
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom';
import { CATEGORY_META } from '../api/types';
import { useAuth } from '../auth/AuthContext';

export function Layout() {
  const [opened, { toggle, close }] = useDisclosure();
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  return (
    <AppShell
      header={{ height: 60 }}
      navbar={{ width: 260, breakpoint: 'sm', collapsed: { mobile: !opened } }}
      padding="md"
    >
      <AppShell.Header>
        <Group h="100%" px="md" justify="space-between">
          <Group>
            <Burger opened={opened} onClick={toggle} hiddenFrom="sm" size="sm" />
            <Text component={Link} to="/" fw={800} size="xl" c="grape">
              🎉 Moja Slavica
            </Text>
          </Group>
          <Group>
            {user ? (
              <>
                <Text size="sm" visibleFrom="sm">
                  Zdravo, {user.full_name}!
                </Text>
                <Button
                  variant="light"
                  onClick={() => {
                    logout();
                    navigate('/');
                  }}
                >
                  Odjava
                </Button>
              </>
            ) : (
              <>
                <Button variant="light" component={Link} to="/prijava">
                  Prijava
                </Button>
                <Button component={Link} to="/registracija">
                  Registracija
                </Button>
              </>
            )}
          </Group>
        </Group>
      </AppShell.Header>

      <AppShell.Navbar p="sm">
        <MantineNavLink component={NavLink} to="/" label="Početna" onClick={close} />
        <MantineNavLink
          component={NavLink}
          to="/graditelj"
          label="🪄 Graditelj slavlja"
          onClick={close}
        />
        <MantineNavLink
          component={NavLink}
          to="/moja-slavlja"
          label="🗓️ Moja slavlja"
          onClick={close}
        />
        <Text size="xs" c="dimmed" mt="md" mb={4} px="xs" tt="uppercase">
          Ponuda
        </Text>
        {Object.values(CATEGORY_META).map((meta) => (
          <MantineNavLink
            key={meta.slug}
            component={NavLink}
            to={`/ponuda/${meta.slug}`}
            label={`${meta.emoji} ${meta.label}`}
            onClick={close}
          />
        ))}
      </AppShell.Navbar>

      <AppShell.Main>
        <Outlet />
      </AppShell.Main>
    </AppShell>
  );
}
