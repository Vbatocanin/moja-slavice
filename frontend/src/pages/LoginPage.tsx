import { Anchor, Button, Container, Paper, PasswordInput, Stack, Text, TextInput, Title } from '@mantine/core';
import { notifications } from '@mantine/notifications';
import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../auth/AuthContext';

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await login(email, password);
      navigate('/graditelj');
    } catch {
      notifications.show({ color: 'red', message: 'Pogrešna e-pošta ili lozinka.' });
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Container size={420} my={40}>
      <Title ta="center">Prijava</Title>
      <Paper withBorder shadow="sm" p="lg" mt="lg" component="form" onSubmit={handleSubmit}>
        <Stack>
          <TextInput
            label="E-pošta"
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.currentTarget.value)}
          />
          <PasswordInput
            label="Lozinka"
            required
            value={password}
            onChange={(e) => setPassword(e.currentTarget.value)}
          />
          <Button type="submit" loading={submitting}>
            Prijavi se
          </Button>
          <Text size="sm" ta="center">
            Nemaš nalog?{' '}
            <Anchor component={Link} to="/registracija">
              Registruj se
            </Anchor>
          </Text>
        </Stack>
      </Paper>
    </Container>
  );
}
