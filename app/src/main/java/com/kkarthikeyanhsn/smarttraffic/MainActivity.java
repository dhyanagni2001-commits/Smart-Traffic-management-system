package com.kkarthikeyanhsn.smarttraffic;

import androidx.appcompat.app.AppCompatActivity;
import androidx.appcompat.widget.AppCompatButton;

import android.annotation.SuppressLint;
import android.graphics.Color;
import android.os.AsyncTask;
import android.os.Bundle;
import android.view.View;
import android.widget.ProgressBar;
import android.widget.TextView;

import com.ubidots.ApiClient;
import com.ubidots.Value;
import com.ubidots.Variable;

public class MainActivity extends AppCompatActivity {

    private Server server;

    private TextView mLane1, mLane2, mLane3, mLane4, selectedLane, prevLane, mStatus;
    private AppCompatButton mReset;
    private ProgressBar mProgress;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        server = Server.getInstance();
        mStatus = findViewById(R.id.status);

        mProgress = findViewById(R.id.progress);

        mLane1 = findViewById(R.id.lane_1);
        mLane2 = findViewById(R.id.lane_2);
        mLane3 = findViewById(R.id.lane_3);
        mLane4 = findViewById(R.id.lane_4);

        mLane1.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View view) {
                toggle(view);
            }
        });

        mLane2.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View view) {
                toggle(view);
            }
        });

        mLane3.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View view) {
                toggle(view);
            }
        });

        mLane4.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View view) {
                toggle(view);
            }
        });

        mReset = findViewById(R.id.reset);

        mReset.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View view) {
                reset();
            }
        });

        syncLaneState();
    }

    private void syncLaneState(){
        greyOutAllButtons();
        SyncUbiDots syncAPI = new SyncUbiDots();
        syncAPI.execute();
    }

    private void reset(){
        if(selectedLane==null){
            mStatus.setText("LANE States are Already Reset!");
            return;
        }
        prevLane = selectedLane;
        ResetUbiDots resetAPI = new ResetUbiDots();
        resetAPI.execute();
    }

    private void toggle(View v){
        if(selectedLane==v){
            mStatus.setText("LANE state is already ON!");
            return;
        }
        greyOutAllButtons();
        prevLane = selectedLane;
        selectedLane = (TextView)v;
        enableButton(selectedLane);
        OverrideUbiDots overrideAPI = new OverrideUbiDots();
        overrideAPI.execute();
    }

    private void disable(){
        mProgress.setVisibility(View.VISIBLE);
        disableAllButtons();
        mReset.setEnabled(false);
    }

    private void enable(){
        mProgress.setVisibility(View.INVISIBLE);
        enableAllButtons();
        mReset.setEnabled(true);
    }

    private void greyOutAllButtons(){
        disableButton(mLane1);
        disableButton(mLane2);
        disableButton(mLane3);
        disableButton(mLane4);
    }

    private void disableAllButtons(){
        mLane1.setEnabled(false);
        mLane2.setEnabled(false);
        mLane3.setEnabled(false);
        mLane4.setEnabled(false);
    }

    private void enableAllButtons(){
        mLane1.setEnabled(true);
        mLane2.setEnabled(true);
        mLane3.setEnabled(true);
        mLane4.setEnabled(true);
    }

    private void disableButton(TextView tv){
        tv.setTextColor(Color.rgb(119,119,119));
        tv.setBackgroundColor(Color.rgb(202,202,202));
    }

    private void enableButton(TextView tv){
        tv.setTextColor(Color.rgb(255,255,255));
        tv.setBackgroundColor(Color.rgb(55,0,179));
    }

    @SuppressLint("StaticFieldLeak")
    public class OverrideUbiDots extends AsyncTask<Void, Integer, Integer> {

        @Override
        protected void onPreExecute() {
            super.onPreExecute();
            disable();
        }

        @Override
        protected Integer doInBackground(Void... params) {
            try{
                int lane;

                publishProgress(-1);

                ApiClient apiClient = new ApiClient(Server.API_KEY);
                Variable mLaneValue1, mLaneValue2, mLaneValue3, mLaneValue4;

                mLaneValue1 = apiClient.getVariable(Server.LANE_1);
                mLaneValue2 = apiClient.getVariable(Server.LANE_2);
                mLaneValue3 = apiClient.getVariable(Server.LANE_3);
                mLaneValue4 = apiClient.getVariable(Server.LANE_4);

                mLaneValue1.saveValue(0);
                mLaneValue2.saveValue(0);
                mLaneValue3.saveValue(0);
                mLaneValue4.saveValue(0);

                if(selectedLane==mLane1){
                    lane = 1;
                    publishProgress(1);
                    mLaneValue1.saveValue(1);
                }else if(selectedLane==mLane2){
                    lane = 2;
                    publishProgress(2);
                    mLaneValue2.saveValue(1);
                }else if(selectedLane==mLane3){
                    lane = 3;
                    publishProgress(3);
                    mLaneValue3.saveValue(1);
                }else {
                    lane = 4;
                    publishProgress(4);
                    mLaneValue4.saveValue(1);
                }

                return lane;
            }catch (Exception e){
                e.printStackTrace();
                return -1;
            }
        }

        @Override
        protected void onProgressUpdate(Integer... values) {
            super.onProgressUpdate(values);
            int value = values[0];
            if(value==-1){
                mStatus.setText("Updating LANE state...");
            }else{
                mStatus.setText("Updating LANE-"+value+" state...");
            }
        }

        @Override
        protected void onPostExecute(Integer result) {
            super.onPostExecute(result);
            enable();
            if(result==-1){
                selectedLane = prevLane;
                greyOutAllButtons();
                enableButton(selectedLane);
                mStatus.setText("Something Went Wrong!");
            }else{
                mStatus.setText("Successfully Updated LANE-"+result+" State!");
            }
        }
    }

    @SuppressLint("StaticFieldLeak")
    public class ResetUbiDots extends AsyncTask<Void, Void, Boolean> {

        @Override
        protected void onPreExecute() {
            super.onPreExecute();
            disable();
        }

        @Override
        protected Boolean doInBackground(Void... params) {
            try{
                publishProgress();

                ApiClient apiClient = new ApiClient(Server.API_KEY);
                Variable mLaneValue1, mLaneValue2, mLaneValue3, mLaneValue4;

                mLaneValue1 = apiClient.getVariable(Server.LANE_1);
                mLaneValue2 = apiClient.getVariable(Server.LANE_2);
                mLaneValue3 = apiClient.getVariable(Server.LANE_3);
                mLaneValue4 = apiClient.getVariable(Server.LANE_4);

                mLaneValue1.saveValue(0);
                mLaneValue2.saveValue(0);
                mLaneValue3.saveValue(0);
                mLaneValue4.saveValue(0);

                selectedLane = null;
                return true;
            }catch (Exception e){
                e.printStackTrace();
                selectedLane = prevLane;
                return false;
            }
        }

        @Override
        protected void onProgressUpdate(Void... values) {
            super.onProgressUpdate(values);
            mStatus.setText("Resetting LANE states...");
        }

        @Override
        protected void onPostExecute(Boolean isValid) {
            super.onPostExecute(isValid);
            enable();
            greyOutAllButtons();
            if(!isValid){
                selectedLane = prevLane;
                enableButton(selectedLane);
                mStatus.setText("Something Went Wrong!");
            }else{
                mStatus.setText("LANE states reset successfully!");
            }
        }
    }

    @SuppressLint("StaticFieldLeak")
    public class SyncUbiDots extends AsyncTask<Void, Integer, Boolean> {

        @Override
        protected void onPreExecute() {
            super.onPreExecute();
            disable();
        }

        @Override
        protected Boolean doInBackground(Void... params) {
            try{
                publishProgress(-1);

                ApiClient apiClient = new ApiClient(Server.API_KEY);
                Variable mLaneValue1, mLaneValue2, mLaneValue3, mLaneValue4;

                mLaneValue1 = apiClient.getVariable(Server.LANE_1);
                mLaneValue2 = apiClient.getVariable(Server.LANE_2);
                mLaneValue3 = apiClient.getVariable(Server.LANE_3);
                mLaneValue4 = apiClient.getVariable(Server.LANE_4);

                double value = -1;
                selectedLane = null;

                Value[] values;

                publishProgress(1);

                values = mLaneValue1.getValues();
                value = (values.length==0 ? 0 : values[0].getValue());
                if(value==1){
                    selectedLane = mLane1;
                }

                publishProgress(2);

                values = mLaneValue2.getValues();
                value = (values.length==0 ? 0 : values[0].getValue());
                if(value==1){
                    selectedLane = mLane2;
                }

                publishProgress(3);

                values = mLaneValue3.getValues();
                value = (values.length==0 ? 0 : values[0].getValue());
                if(value==1){
                    selectedLane = mLane3;
                }

                publishProgress(4);

                values = mLaneValue4.getValues();
                value = (values.length==0 ? 0 : values[0].getValue());
                if(value==1){
                    selectedLane = mLane4;
                }

                return true;
            }catch (Exception e){
                e.printStackTrace();
                selectedLane = null;
                return false;
            }
        }

        @Override
        protected void onProgressUpdate(Integer... values) {
            super.onProgressUpdate(values);
            int value = values[0];
            if(value==-1){
                mStatus.setText("Synchronizing LANE states...");
            }else{
                mStatus.setText("Reading LANE-"+value+" state...");
            }
        }

        @Override
        protected void onPostExecute(Boolean isValid) {
            super.onPostExecute(isValid);
            mProgress.setVisibility(View.INVISIBLE);
            if(!isValid){
                mStatus.setText("Something Went Wrong!");
            }else{
                enable();
                mStatus.setText("LANE states synchronized successfully!");
                if(selectedLane!=null){
                    enableButton(selectedLane);
                }
            }
        }
    }
}