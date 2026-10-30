> Examples are TypeScript. The principles are language-agnostic.

## Immutability

```typescript
// ✅ PREFER: Spread operator for state updates
const updatedUser = { ...user, name: 'New Name' }
const updatedArray = [...items, newItem]

// ⚠️ AVOID in most cases, but document intentional mutations:
// Deliberately mutating local accumulator for performance with large arrays
const result: string[] = []
for (const item of items) result.push(transform(item))
```

## Error Handling

```typescript
// ✅ GOOD: explicit timeout, status check, cause preserved
async function fetchData(url: string) {
  try {
    const response = await fetch(url, { signal: AbortSignal.timeout(5_000) })
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`)
    }
    return await response.json()
  } catch (error) {
    throw new Error(`Failed to fetch ${url}`, { cause: error })
  }
}

// ❌ BAD: no timeout, no status check
async function fetchData(url) {
  const response = await fetch(url)
  return response.json()
}

// ❌ BAD: drops the cause and logs at every layer that rethrows
//   catch (error) { console.error('Fetch failed:', error); throw new Error('Failed to fetch data') }
```

Timeouts, retries, idempotency, and logging: `failure-paths.md`.

## Async/Await

```typescript
// ✅ GOOD: Parallel execution when possible
const [users, markets, stats] = await Promise.all([
  fetchUsers(),
  fetchMarkets(),
  fetchStats()
])

// ❌ BAD: Sequential when unnecessary
const users = await fetchUsers()
const markets = await fetchMarkets()
const stats = await fetchStats()
```

## Type Safety

```typescript
// ✅ GOOD: Proper types
interface Market {
  id: string
  name: string
  status: 'active' | 'resolved' | 'closed'
  created_at: Date
}

function getMarket(id: string): Promise<Market> { }

// ❌ BAD: Using 'any'
function getMarket(id: any): Promise<any> { }
```