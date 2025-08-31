import React, { useEffect } from "react";
import PatientForm from "./PatientForm";
import PatientProfile from "./PatientProfile";
import { useGlobalContext } from "./context";
import SkeletonLoader from "./SkeletonLoader"; // We'll use this for a better loading experience

const Dashboard = () => {
  // Get the new loading and error states from the context
  const { data, fetchData, loading, dataError, handleInputChange, handleFormSubmit } = useGlobalContext();

  useEffect(() => {
    fetchData();
  }, []);

  // 1. Show a loading state while fetching data
  if (loading) {
    return (
      <div className="pt-24">
        <SkeletonLoader />
      </div>
    );
  }

  // 2. Show an error message if the API call failed
  if (dataError) {
    return (
      <div className="pt-24 text-center text-red-500 text-xl">
        <p>Error: {dataError}</p>
      </div>
    );
  }

  // 3. Show the correct component based on whether the user is new
  return (
    <div className="pt-24">
      {data.new_patient ? (
        <PatientForm patientData={data} handleInputChange={handleInputChange} handleFormSubmit={handleFormSubmit} />
      ) : (
        <PatientProfile responseData={data} />
      )}
    </div>
  );
};

export default Dashboard;
