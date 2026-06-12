import { Anchor, Button, Container, Paper, PasswordInput, Stack, Text, TextInput, Title } from '@mantine/core';
import { notifications } from '@mantine/notifications';
import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../auth/AuthContext';

export function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [city, setCity] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await register(email, password, fullName, city);
      navigate('/graditelj');
    } catch (err: any) {
      const detail = err?.response?.data?.detail ?? 'Registracija nije uspela.';
      notifications.show({ color: 'red', message: String(detail) });
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Container size={420} my={40}>
      <Title ta="center">Registracija</Title>
      <Paper withBorder shadow="sm" p="lg" mt="lg" component="form" onSubmit={handleSubmit}>
        <Stack>
          <TextInput
            label="Ime i prezime"
            required
            value={fullName}
            onChange={(e) => setFullName(e.currentTarget.value)}
          />
          <TextInput
            label="E-pošta"
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.currentTarget.value)}
          />
          <PasswordInput
            label="Lozinka (min. 6 znakova)"
            required
            value={password}
            onChange={(e) => setPassword(e.currentTarget.value)}
          />
          <TextInput
            label="Grad"
            placeholder="npr. Beograd"
            value={city}
            onChange={(e) => setCity(e.currentTarget.value)}
          />
          <Button type="submit" loading={submitting}>
            Napravi nalog
          </Button>
          <Text size="sm" ta="center">
            Već imaš nalog?{' '}
            <Anchor component={Link} to="/prijava">
              Prijavi se
            </Anchor>
          </Text>
        </Stack>
      </Paper>
    </Container>
  );
}
