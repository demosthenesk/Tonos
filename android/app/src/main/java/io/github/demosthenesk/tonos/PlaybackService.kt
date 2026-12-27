package io.github.demosthenesk.tonos

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Build
import android.os.IBinder
import android.os.PowerManager

/** Κρατά τον ήχο ζωντανό με κλειστή οθόνη, με ειδοποίηση και κουμπί διακοπής. Τον ήχο τον κάνει ο Player. */
class PlaybackService : Service() {
    private var wake: PowerManager.WakeLock? = null

    override fun onBind(i: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        Player.init(this)
        // Χωρίς όριο χρόνου μόνο όταν το ζήτησε ο χρήστης· αφήνεται πάντα στην onDestroy.
        wake = getSystemService(PowerManager::class.java).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "tonos:play")
            .apply { setReferenceCounted(false) }
    }

    override fun onStartCommand(i: Intent?, flags: Int, id: Int): Int {
        if (i?.action == STOP) {
            Player.stop()
            if (!Player.stopping) stopSelf(id)
            return START_NOT_STICKY
        }
        val n = notification(this)
        if (Build.VERSION.SDK_INT >= 29) startForeground(ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK)
        else startForeground(ID, n)
        if (Player.playing || Player.stopping) wake?.acquire(if (Player.minutes == 0) 12 * 3_600_000L else (Player.minutes + 1) * 60_000L)
        else stopSelf(id)
        return START_NOT_STICKY
    }

    /** Ο χρήστης έκλεισε την εφαρμογή από τις πρόσφατες: δεν μένει τόνος να παίζει ξεχασμένος. */
    override fun onTaskRemoved(i: Intent?) = Player.stop(fade = 0.3)

    override fun onDestroy() {
        wake?.let { if (it.isHeld) it.release() }
        super.onDestroy()
    }

    companion object {
        private const val STOP = "stop"
        private const val CHANNEL = "playback"
        private const val ID = 1

        fun start(c: Context) {
            val i = Intent(c, PlaybackService::class.java)
            if (Build.VERSION.SDK_INT >= 26) c.startForegroundService(i) else c.startService(i)
        }

        fun stop(c: Context) { c.stopService(Intent(c, PlaybackService::class.java)) }

        fun update(c: Context) = c.getSystemService(NotificationManager::class.java).notify(ID, notification(c))

        private fun notification(c: Context): Notification {
            val b = if (Build.VERSION.SDK_INT >= 26) {
                c.getSystemService(NotificationManager::class.java).createNotificationChannel(
                    NotificationChannel(CHANNEL, tr("Αναπαραγωγή", "Playback"), NotificationManager.IMPORTANCE_LOW))
                Notification.Builder(c, CHANNEL)
            } else @Suppress("DEPRECATION") Notification.Builder(c)
            if (Build.VERSION.SDK_INT >= 31) b.setForegroundServiceBehavior(Notification.FOREGROUND_SERVICE_IMMEDIATE)
            val open = PendingIntent.getActivity(c, 0, Intent(c, MainActivity::class.java)
                .addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP), PendingIntent.FLAG_IMMUTABLE)
            val stop = PendingIntent.getService(c, 1, Intent(c, PlaybackService::class.java).setAction(STOP),
                PendingIntent.FLAG_IMMUTABLE)
            return b.setSmallIcon(R.drawable.ic_wave).setContentTitle(tr("Παίζει: ", "Playing: ") + headline(Player.spec))
                .setContentText(if (Player.spec.risk() > 0) tr("Παίζει, ακόμη κι αν δεν ακούγεται", "Playing, even if you cannot hear it")
                    else describe(Player.spec))
                .setContentIntent(open).setOngoing(true).setShowWhen(false).setVisibility(Notification.VISIBILITY_PUBLIC)
                .setCategory(Notification.CATEGORY_TRANSPORT).setColor(0xFF16A56B.toInt())
                .addAction(Notification.Action.Builder(android.graphics.drawable.Icon.createWithResource(c, R.drawable.ic_stop),
                    tr("Διακοπή", "Stop"), stop).build())
                .setStyle(Notification.MediaStyle().setShowActionsInCompactView(0)).build()
        }
    }
}
