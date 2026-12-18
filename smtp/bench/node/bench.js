// nodemailer on the workloads of bench/README.md. ONLY= picks a workload, ROUNDS= the rounds.
const nodemailer = require('nodemailer');
const MailComposer = require('nodemailer/lib/mail-composer');

const BODY_1K = "Halo Budi, ini adalah pesan percobaan untuk mengukur kecepatan pengiriman surel. Isinya sengaja dibuat kira-kira seribu karakter agar sama untuk setiap klien yang diukur. Baris kedua berisi kalimat yang lain lagi supaya tidak terlalu seragam, tetapi tetap hanya huruf ASCII biasa tanpa tanda baca yang aneh. Terima kasih sudah membaca sampai di sini, semoga harimu menyenangkan dan lancar dalam segala urusan. Pesan ini diulang beberapa kali. Halo Budi, ini adalah pesan percobaan untuk mengukur kecepatan pengiriman surel. Isinya sengaja dibuat kira-kira seribu karakter agar sama untuk setiap klien yang diukur. Baris kedua berisi kalimat yang lain lagi supaya tidak terlalu seragam, tetapi tetap hanya huruf ASCII biasa tanpa tanda baca yang aneh. Terima kasih sudah membaca sampai di sini, semoga harimu menyenangkan dan lancar dalam segala urusan.";

const [host, port] = (process.env.SINK || '127.0.0.1:12525').split(':');
const ROUNDS = parseInt(process.env.ROUNDS || '3');
const want = (n) => !process.env.ONLY || process.env.ONLY === n;

function blob(n) {
  const out = Buffer.alloc(n);
  for (let i = 0; i < n; i++) out[i] = i % 251;
  return out;
}

const small = (i) => ({
  from: 'Ani <ani@example.com>',
  to: 'Budi <budi@example.org>',
  subject: `Message ${i}`,
  text: BODY_1K,
});

const rich = (i, att) => ({
  from: 'Ani Putri <ani@example.com>',
  to: ['Budi <budi@example.org>', 'Citra <citra@example.org>'],
  cc: 'dewi@example.org',
  subject: `Laporan bulan Desember \u2013 r\u00e9sum\u00e9 ${i}`,
  text: 'Halo Budi,\n\nLaporan bulan ini ada di lampiran. Caf\u00e9 \u2615 dan teh \u2013 semuanya aman.\n' + BODY_1K,
  html: '<html><body><p>Halo <b>Budi</b>,</p><p>Laporan bulan ini ada di lampiran. Caf\u00e9 \u2615 dan teh \u2013 semuanya aman.</p><p>' + BODY_1K + '</p></body></html>',
  attachments: [{ filename: 'laporan.pdf', content: att, contentType: 'application/pdf' }],
});

function transport(size) {
  return nodemailer.createTransport({
    host, port: parseInt(port), secure: false, ignoreTLS: true, name: 'localhost',
    pool: true, maxConnections: size, maxMessages: Infinity,
  });
}

async function best(name, f) {
  if (!want(name)) return;
  let b = 1e18;
  for (let r = 0; r < ROUNDS; r++) {
    const t = process.hrtime.bigint();
    await f();
    const d = Number(process.hrtime.bigint() - t) / 1e6;
    if (d < b) b = d;
  }
  console.log(`${name} ${b.toFixed(2)}`);
}

const buildBytes = (opts) => new Promise((res, rej) => new MailComposer(opts).compile().build((e, b) => (e ? rej(e) : res(b.length))));

(async () => {
  const att = blob(10000);
  if (want('startup')) {
    const t = process.hrtime.bigint();
    const tr = transport(1);
    await tr.sendMail(small(0));
    tr.close();
    console.log(`startup ${(Number(process.hrtime.bigint() - t) / 1e6).toFixed(2)}`);
  }
  await best('seq_small_5000', async () => {
    const tr = transport(1);
    for (let i = 0; i < 5000; i++) await tr.sendMail(small(i));
    tr.close();
  });
  await best('seq_rich_2000', async () => {
    const tr = transport(1);
    for (let i = 0; i < 2000; i++) await tr.sendMail(rich(i, att));
    tr.close();
  });
  await best('pool_small_c16_20000', async () => {
    const tr = transport(8);
    const worker = async (w) => {
      for (let i = 0; i < 1250; i++) await tr.sendMail(small(w * 1250 + i));
    };
    await Promise.all(Array.from({ length: 16 }, (_, w) => worker(w)));
    tr.close();
  });
  const big = want('large_10mb') ? blob(10000000) : null;
  await best('large_10mb', async () => {
    const tr = transport(1);
    await tr.sendMail({ from: 'ani@example.com', to: 'budi@example.org', subject: '10 MB', text: 'attached', attachments: [{ filename: 'big.bin', content: big }] });
    tr.close();
  });
  await best('build_small_100k', async () => {
    let n = 0;
    for (let i = 0; i < 100000; i++) n += await buildBytes(small(i));
    if (n === 0) console.log('empty');
  });
  await best('build_rich_20k', async () => {
    let n = 0;
    for (let i = 0; i < 20000; i++) n += await buildBytes(rich(i, att));
    if (n === 0) console.log('empty');
  });
})();
