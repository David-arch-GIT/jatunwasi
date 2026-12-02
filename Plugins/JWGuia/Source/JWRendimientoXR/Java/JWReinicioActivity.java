// Jatun Wasi - JWReinicioActivity (2026-12-02)
// Guardian DENTRO del APK (sobrevive a reinicios del visor, no necesita la PC): cuando el vigilante nativo
// (JWRendimientoXRModule.cpp) detecta que la app dejo de dibujar, la app abre esta actividad invisible en OTRO proceso
// (":jwreinicio"), que termina el proceso congelado y vuelve a abrir JatunWasi (patron "ProcessPhoenix").
package com.jatunwasi.guardian;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.util.Log;

public class JWReinicioActivity extends Activity
{
	@Override
	protected void onCreate(Bundle savedInstanceState)
	{
		super.onCreate(savedInstanceState);
		int pid = getIntent().getIntExtra("jw_pid", -1);
		Log.w("JWGuardian", "reinicio: termino el proceso congelado " + pid + " y vuelvo a abrir la app");
		if (pid > 0)
		{
			android.os.Process.killProcess(pid);
		}
		try { Thread.sleep(1500); } catch (InterruptedException e) { }
		try
		{
			Intent i = getPackageManager().getLaunchIntentForPackage(getPackageName());
			if (i != null)
			{
				i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
				startActivity(i);
			}
		}
		catch (Exception e)
		{
			Log.e("JWGuardian", "reinicio: no se pudo abrir la app: " + e);
		}
		finish();
		Runtime.getRuntime().exit(0);
	}
}
