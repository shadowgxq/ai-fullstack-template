import { describe, expect, it } from 'vitest';
import { mockAuthGateway } from './auth.mock';

const registration = { email: 'person@example.com', password: 'Passw0rd123', code: '123456' };

describe('demo account names', () => {
  it.each(['\ufeff', ' alice '])(
    'keeps %j intact when registering and logging in',
    async (username) => {
      const created = await mockAuthGateway.register({ ...registration, username });
      expect(created.user.username).toBe(username);
      const loggedIn = await mockAuthGateway.passwordLogin({
        username,
        password: registration.password,
      });
      expect(loggedIn.user.username).toBe(username);
    },
  );

  it('rejects a blank username and keeps the reserved demo account', async () => {
    await expect(
      mockAuthGateway.register({ ...registration, username: '\u0085' }),
    ).rejects.toMatchObject({
      code: 'USERNAME_INVALID',
    });
    await expect(
      mockAuthGateway.register({ ...registration, username: 'admin' }),
    ).rejects.toMatchObject({
      code: 'USERNAME_TAKEN',
    });
    const loggedIn = await mockAuthGateway.passwordLogin({
      username: 'admin',
      password: 'admin123',
    });
    expect(loggedIn.user.admin).toBe(true);
  });
});
