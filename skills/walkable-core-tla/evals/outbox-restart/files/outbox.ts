export type Disk = { read(): Draft | null; write(draft: Draft | null): Promise<void> };
export type Draft = { text: string };

/** The server ignores a message whose key it already has. */
export type Server = { post(key: string, text: string): Promise<void> };

export class Outbox {
  private draft: Draft | null;
  private key: string | null = null;

  constructor(private disk: Disk, private server: Server, private newKey: () => string) {
    // After a restart of the app, an unsent draft is still there.
    this.draft = disk.read();
  }

  async write(text: string) {
    this.draft = { text };
    await this.disk.write(this.draft);
  }

  /** The app calls this at its start and when the network comes back. */
  async flush() {
    if (!this.draft) return;
    this.key ??= this.newKey();
    await this.server.post(this.key, this.draft.text);
    this.draft = null;
    this.key = null;
    await this.disk.write(null);
  }
}
