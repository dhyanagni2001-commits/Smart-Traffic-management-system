package com.kkarthikeyanhsn.smarttraffic;

import android.app.Application;

public class Server extends Application {

    private static Server mInstance;

    public static final String API_KEY = BuildConfig.FLAVOR.equals("dev") ? "BBFF-f075c3656a375fa6cd0ec2fddf4d37b0ab2" : "BBFF-f2496d50080a6253022fe2a0b01a7a1d345";
    public static final String LANE_1 = BuildConfig.FLAVOR.equals("dev") ? "5f29d2721d847228beb32fd6" : "5f4b41671d84725f0b25894b";
    public static final String LANE_2 = BuildConfig.FLAVOR.equals("dev") ? "5f29d27b1d8472278b6e71a1" : "5f4b42ad1d8472651ba86ee9";
    public static final String LANE_3 = BuildConfig.FLAVOR.equals("dev") ? "5f29d29c1d84722926f99e85" : "5f4b42b31d84726523a5d68c";
    public static final String LANE_4 = BuildConfig.FLAVOR.equals("dev") ? "5f29d2a41d84722959e429fc" : "5f4b4b8a1d847208f1020eb7";
    public static final String AUTH = BuildConfig.FLAVOR.equals("dev") ? "5f4b93131d84721df74f10b1" : "5f4b4ab81d84720648554d3e";
    public static final String PASS = BuildConfig.FLAVOR.equals("dev") ? "5f4b93261d84721ea013cbb0" : "5f4b4c8e1d84720d28fc4886";

    @Override
    public void onCreate() {
        super.onCreate();

        mInstance = this;
    }

    public static synchronized Server getInstance() {
        return mInstance;
    }
}
