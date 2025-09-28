package com.kkarthikeyanhsn.smarttraffic;

import androidx.appcompat.app.AppCompatActivity;
import androidx.appcompat.widget.AppCompatButton;

import android.annotation.SuppressLint;
import android.content.Intent;
import android.os.AsyncTask;
import android.os.Bundle;
import android.view.View;
import android.widget.EditText;
import android.widget.ImageView;
import android.widget.ProgressBar;
import android.widget.TextView;

import com.ubidots.ApiClient;
import com.ubidots.Value;
import com.ubidots.Variable;

import java.util.Map;
import java.util.Objects;

public class LoginActivity extends AppCompatActivity {

    private Server server;

    private EditText mUsername, mPassword;
    private AppCompatButton mLogin;
    private TextView mStatus;
    private ProgressBar mProgress;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_login);

        server = Server.getInstance();
        mStatus = findViewById(R.id.status);

        ImageView iv = findViewById(R.id.logo);
        if(BuildConfig.FLAVOR.equals("dev")){
            iv.setImageResource(R.drawable.logo_test);
        }else{
            iv.setImageResource(R.drawable.logo);
        }

        mUsername = findViewById(R.id.username);
        mPassword = findViewById(R.id.password);
        mProgress = findViewById(R.id.progress);
        mLogin = findViewById(R.id.loginButton);
        mLogin.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View view) {
                login();
            }
        });
    }

    private void login(){
        if(mUsername.getText().toString().isEmpty() || mPassword.getText().toString().isEmpty()){
            mStatus.setText("Enter The Username & Password 1st!");
        }else{
            LoginUbiDots loginAPI = new LoginUbiDots();
            loginAPI.execute();
        }
    }

    @SuppressLint("StaticFieldLeak")
    public class LoginUbiDots extends AsyncTask<Void, Integer, Boolean> {

        private String username, password;
        private volatile boolean isAuthValid;

        @Override
        protected void onPreExecute() {
            super.onPreExecute();
            username = mUsername.getText().toString();
            password = mPassword.getText().toString();
            mProgress.setVisibility(View.VISIBLE);
            mLogin.setEnabled(false);
        }

        @Override
        protected Boolean doInBackground(Void... params) {
            try{
                isAuthValid = false;
                publishProgress(0);

                ApiClient apiClient = new ApiClient(Server.API_KEY);
                Variable mAuth = apiClient.getVariable(Server.AUTH);
                Variable mPass = apiClient.getVariable(Server.PASS);

                Value[] authValues = mAuth.getValues();
                Map<String, Object> authContext;
                String authData;
                for(Value authValue : authValues){
                    authContext = authValue.getContext();
                    authData = (String) authContext.get("email");
                    if(Objects.requireNonNull(authData).equals(username)){
                        publishProgress(1);
                        Value[] passValues = mPass.getValues();
                        Map<String, Object> passContext;
                        String passData;
                        publishProgress(2);
                        for(Value passValue : passValues){
                            passContext = passValue.getContext();
                            passData = (String) passContext.get("password");
                            if(Objects.requireNonNull(passData).equals(password)){
                                isAuthValid = true;
                                return true;
                            }
                        }
                    }
                }
                publishProgress(3);
                return true;
            }catch (Exception e){
                e.printStackTrace();
                return false;
            }
        }

        @Override
        protected void onProgressUpdate(Integer... values) {
            super.onProgressUpdate(values);
            int value = values[0];
            switch (value){
                case 0:
                    mStatus.setText("Validating Credentials...");
                    break;
                case 1:
                    mStatus.setText("Username Validated!");
                    break;
                case 2:
                    mStatus.setText("Verifying password...");
                    break;
                case 3:
                    mStatus.setText("Username or Password Incorrect!");
                    break;
            }
        }

        @Override
        protected void onPostExecute(Boolean isValid) {
            super.onPostExecute(isValid);
            mProgress.setVisibility(View.INVISIBLE);
            mLogin.setEnabled(true);
            if(isValid){
                if(isAuthValid){
                    Intent i = new Intent(LoginActivity.this, MainActivity.class);
                    startActivity(i);
                    finish();
                }
            }else{
                mStatus.setText("Something Went Wrong!");
            }
        }
    }
}