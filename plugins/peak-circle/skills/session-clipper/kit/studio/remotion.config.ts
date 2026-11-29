import { Config } from "@remotion/cli/config";

// RAM cap (18 GB Mac): default is half the cores = 6 browser tabs, which
// swaps the machine when several Claude sessions are open. 3 tabs keeps
// renders steady; override per run with --concurrency if the Mac is idle.
Config.setConcurrency(3);
Config.setOffthreadVideoCacheSizeInBytes(512 * 1024 * 1024);
