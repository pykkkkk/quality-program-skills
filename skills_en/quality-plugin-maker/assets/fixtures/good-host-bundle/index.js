export const inject = ['tools']

/**
 * Fixture plugin: registers one tool and cleans it up on dispose.
 */
export function apply(ctx) {
  return ctx.effect(() => {
    const off = ctx.tools.register({ name: 'good-ping', description: 'Ping.' })
    return () => off()
  })
}
