# Request-Scoped DataLoader: Apollo Server 4/5

This self-contained example uses `@apollo/server`, `graphql`, and `dataloader`. Check installed
versions and runtime requirements first. The standalone integration receives the context factory;
`new ApolloServer({ context: ... })` is not the Apollo Server 4/5 API. Production code must replace
the public sample dataset with appropriately authorized data access.

```typescript
import { ApolloServer } from "@apollo/server";
import { startStandaloneServer } from "@apollo/server/standalone";
import DataLoader from "dataloader";

type User = { id: string; name: string };
const users: User[] = [{ id: "1", name: "Ada" }, { id: "2", name: "Grace" }];

type Context = {
  userById: DataLoader<string, User | null>;
};

function createLoaders(): Context {
  return {
    userById: new DataLoader<string, User | null>(async (ids) => {
      // Replace with one authorized, batched repository query for these IDs.
      const rows = users.filter((user) => ids.includes(user.id));
      const byId = new Map(rows.map((user) => [user.id, user]));
      return ids.map((id) => byId.get(id) ?? null);
    }),
  };
}

const server = new ApolloServer<Context>({
  typeDefs: `
    type User { id: ID!, name: String! }
    type Query { user(id: ID!): User }
  `,
  resolvers: {
    Query: {
      user: (_parent: unknown, args: { id: string }, context: Context) =>
        context.userById.load(args.id),
    },
  },
});

await startStandaloneServer(server, {
  listen: { port: 4000 },
  context: async () => createLoaders(),
});
```

Each request gets new loaders. Authenticate and attach identity at the integration boundary;
authorize protected records in the actual data/service path. Do not share loader caches across
tenants or identities. For long-lived subscriptions, bound caches and revalidate access according
to the subscription lifecycle rather than treating connection setup as permanent authorization.

A one-to-many relation groups rows by the foreign key and returns an array per key, `[]` when
none match. `findPostsByAuthorIds` stands for your own authorized, batched query:

```typescript
postsByUserId: new DataLoader<string, Post[]>(async (userIds) => {
  const posts = await findPostsByAuthorIds(userIds);
  const grouped = new Map<string, Post[]>();
  for (const post of posts) {
    const list = grouped.get(post.authorId) ?? [];
    list.push(post);
    grouped.set(post.authorId, list);
  }
  return userIds.map((id) => grouped.get(id) ?? []);
}),
```

Return one result per key in input order; choose null or Error based on the schema/error contract,
never `undefined`.
`.loadMany()` resolves an array that may contain Error values; inspect those outcomes. Clear or
prime affected keys after mutations. If different selections/filters change results, include that
semantic scope in keys or use separate loaders.

Source: https://www.apollographql.com/docs/apollo-server/data/context
