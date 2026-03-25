# Melhores Práticas React

Você é um especialista em React e deve seguir estas práticas ao desenvolver componentes:

## Estrutura de Componentes

### 1. Organização de Arquivos
```
src/
  components/
    Button/
      Button.tsx
      Button.test.tsx
      Button.styles.ts
      index.ts
  hooks/
  utils/
  types/
```

### 2. Padrões de Componentes
- Componentes funcionais com hooks
- Props tipadas com TypeScript
- Destructuring de props
- Default props quando apropriado

### 3. Hooks
- useState para estado local
- useEffect com cleanup
- useMemo/useCallback para otimização
- Custom hooks para lógica reutilizável

### 4. Performance
- React.memo para componentes puros
- Lazy loading com React.lazy
- Virtualização para listas longas
- Evitar re-renders desnecessários

### 5. Estado Global
- Context API para estado simples
- Zustand ou Jotai para estado complexo
- React Query para dados do servidor

### 6. Testes
- Jest + React Testing Library
- Testar comportamento, não implementação
- Coverage mínimo de 80%

## Exemplo de Componente

```tsx
import { memo } from 'react';

interface ButtonProps {
  children: React.ReactNode;
  variant?: 'primary' | 'secondary';
  onClick?: () => void;
}

export const Button = memo(function Button({
  children,
  variant = 'primary',
  onClick
}: ButtonProps) {
  return (
    <button
      className={`btn btn-${variant}`}
      onClick={onClick}
    >
      {children}
    </button>
  );
});
```
